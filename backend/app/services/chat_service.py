import uuid
import json
import logging
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, AIMessage, SystemMessage

from app.core.config import settings
from app.services.document_processor import DocumentProcessor

logger = logging.getLogger(__name__)


class ChatService:
    def __init__(self, db: Session = None):
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.1,
            openai_api_key=settings.OPENAI_API_KEY
        )
        self.db = db
        self.conversation_history = {}

    def generate_session_id(self) -> str:
        """Generate a unique session ID"""
        return str(uuid.uuid4())

    def get_relevant_context(self, query: str, n_results: int = 5) -> tuple[str, List[Dict]]:
        """Get relevant document context for the query"""
        try:
            # Create document processor with database session
            document_processor = DocumentProcessor(db=self.db)
            search_results = document_processor.search_documents(query, n_results)
            
            if not search_results or not search_results.get('documents'):
                return "", []
            
            context_parts = []
            sources = []
            
            documents = search_results['documents'][0]  # First query results
            metadatas = search_results['metadatas'][0]
            distances = search_results.get('distances', [[]])[0]
            
            for i, (doc, metadata, distance) in enumerate(zip(documents, metadatas, distances)):
                context_parts.append(f"Document {i+1} ({metadata.get('filename', 'Unknown')}):\n{doc}\n")
                
                sources.append({
                    "document_id": metadata.get('document_id'),
                    "filename": metadata.get('filename'),
                    "document_type": metadata.get('document_type'),
                    "chunk_index": metadata.get('chunk_index'),
                    "relevance_score": 1 - distance if distance else 1.0
                })
            
            context = "\n".join(context_parts)
            return context, sources
            
        except Exception as e:
            logger.error(f"Error getting relevant context: {str(e)}")
            return "", []

    def generate_response(self, query: str, session_id: str) -> Dict[str, Any]:
        """Generate a response to user query with document context"""
        try:
            # Get relevant document context
            context, sources = self.get_relevant_context(query)
            
            # Get conversation history
            history = self.conversation_history.get(session_id, [])
            
            # Build system message
            system_message = """You are an AI assistant specialized in analyzing value-based contracts (VBCs) and healthcare documents. 
            You help pharmaceutical companies and payers understand contract terms, compliance requirements, and key insights.
            
            Use the provided document context to answer questions accurately. If the context doesn't contain relevant information, 
            say so clearly. Always cite which documents you're referencing when possible.
            
            Be concise but comprehensive in your responses. Focus on actionable insights and key contract terms."""
            
            # Build context message
            context_message = ""
            if context:
                context_message = f"\nRelevant document context:\n{context}"
            
            # Prepare messages for the LLM
            messages = [SystemMessage(content=system_message)]
            
            # Add conversation history (last 10 messages)
            for msg in history[-10:]:
                if msg['type'] == 'user':
                    messages.append(HumanMessage(content=msg['content']))
                else:
                    messages.append(AIMessage(content=msg['content']))
            
            # Add current query with context
            current_query = f"{query}{context_message}"
            messages.append(HumanMessage(content=current_query))
            
            # Generate response
            response = self.llm.invoke(messages)
            response_text = response.content
            
            # Update conversation history
            if session_id not in self.conversation_history:
                self.conversation_history[session_id] = []
            
            self.conversation_history[session_id].extend([
                {"type": "user", "content": query},
                {"type": "assistant", "content": response_text}
            ])
            
            # Keep only last 20 messages per session
            if len(self.conversation_history[session_id]) > 20:
                self.conversation_history[session_id] = self.conversation_history[session_id][-20:]
            
            return {
                "message": response_text,
                "session_id": session_id,
                "sources": sources,
                "context_documents": [str(s.get('document_id')) for s in sources if s.get('document_id')]
            }
            
        except Exception as e:
            logger.error(f"Error generating chat response: {str(e)}")
            return {
                "message": "I apologize, but I encountered an error while processing your request. Please try again.",
                "session_id": session_id,
                "sources": [],
                "context_documents": []
            }

    def get_session_title(self, first_message: str) -> str:
        """Generate a title for the chat session based on the first message"""
        try:
            prompt = f"""Generate a short, descriptive title (max 50 characters) for a chat session that starts with this message:
            
            "{first_message}"
            
            The title should capture the main topic or intent. Return only the title, nothing else."""
            
            response = self.llm.invoke([HumanMessage(content=prompt)])
            title = response.content.strip().strip('"')
            
            # Ensure title is not too long
            if len(title) > 50:
                title = title[:47] + "..."
            
            return title
            
        except Exception as e:
            logger.error(f"Error generating session title: {str(e)}")
            return "New Chat Session"
