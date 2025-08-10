import os
import uuid
from typing import Optional, Dict, Any, List
from datetime import datetime
import PyPDF2
import pdfplumber
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from sqlalchemy.orm import Session
from sqlalchemy import text
import json
import logging

from app.core.config import settings
from app.models.document import DocumentType, ProcessingStatus
from app.models.embeddings import DocumentEmbedding

logger = logging.getLogger(__name__)


class DocumentProcessor:
    def __init__(self, db: Session = None):
        self.embeddings = OpenAIEmbeddings(openai_api_key=settings.OPENAI_API_KEY)
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0,
            openai_api_key=settings.OPENAI_API_KEY
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        self.db = db

    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        try:
            text = ""
            
            # Try with pdfplumber first (better for complex layouts)
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            # Fallback to PyPDF2 if pdfplumber fails
            if not text.strip():
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
            
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from PDF {file_path}: {str(e)}")
            raise

    def classify_document(self, text: str, filename: str) -> tuple[DocumentType, str]:
        """Classify document type using OpenAI"""
        try:
            prompt = f"""
            Analyze the following document text and filename to classify the document type.
            
            Filename: {filename}
            
            Text (first 2000 characters):
            {text[:2000]}
            
            Classify this document as one of the following types:
            - contract: Legal agreements, contracts, terms of service
            - report: Reports, analysis, studies, research documents
            - invoice: Bills, invoices, payment documents
            - other: Any other type of document
            
            Respond with only the classification and confidence level in this format:
            Type: [contract|report|invoice|other]
            Confidence: [high|medium|low]
            Reasoning: [brief explanation]
            """
            
            response = self.llm.invoke(prompt)
            content = response.content.strip()
            
            # Parse response
            lines = content.split('\n')
            doc_type = DocumentType.OTHER
            confidence = "low"
            
            for line in lines:
                if line.startswith('Type:'):
                    type_str = line.split(':', 1)[1].strip().lower()
                    if type_str in [t.value for t in DocumentType]:
                        doc_type = DocumentType(type_str)
                elif line.startswith('Confidence:'):
                    confidence = line.split(':', 1)[1].strip().lower()
            
            return doc_type, confidence
            
        except Exception as e:
            logger.error(f"Error classifying document: {str(e)}")
            return DocumentType.OTHER, "low"

    def extract_structured_data(self, text: str, doc_type: DocumentType) -> Dict[str, Any]:
        """Extract structured data based on document type"""
        try:
            if doc_type == DocumentType.CONTRACT:
                prompt = f"""
                Extract key information from this contract document:
                
                {text[:3000]}
                
                Extract the following information if available:
                - parties: List of parties involved
                - effective_date: Contract effective date
                - expiration_date: Contract expiration date
                - key_terms: Important terms and conditions
                - payment_terms: Payment related information
                - value: Contract value if mentioned
                
                Return as JSON format.
                """
            elif doc_type == DocumentType.INVOICE:
                prompt = f"""
                Extract key information from this invoice document:
                
                {text[:3000]}
                
                Extract the following information if available:
                - invoice_number: Invoice number
                - date: Invoice date
                - due_date: Payment due date
                - vendor: Vendor/supplier name
                - customer: Customer name
                - total_amount: Total amount
                - line_items: List of items/services
                
                Return as JSON format.
                """
            elif doc_type == DocumentType.REPORT:
                prompt = f"""
                Extract key information from this report document:
                
                {text[:3000]}
                
                Extract the following information if available:
                - title: Report title
                - date: Report date
                - author: Report author
                - summary: Brief summary
                - key_findings: Main findings
                - recommendations: Key recommendations
                
                Return as JSON format.
                """
            else:
                return {"type": "other", "summary": text[:500]}
            
            response = self.llm.invoke(prompt)
            
            # Try to parse JSON response
            try:
                structured_data = json.loads(response.content)
                return structured_data
            except json.JSONDecodeError:
                # If not valid JSON, return basic structure
                return {
                    "type": doc_type.value,
                    "extracted_text": response.content,
                    "summary": text[:500]
                }
                
        except Exception as e:
            logger.error(f"Error extracting structured data: {str(e)}")
            return {"type": doc_type.value, "error": str(e)}

    def store_in_vector_db(self, document_id: int, text: str, metadata: Dict[str, Any]):
        """Store document chunks in PostgreSQL with pgvector"""
        try:
            # Split text into chunks
            chunks = self.text_splitter.split_text(text)
            
            # Generate embeddings for each chunk
            chunk_embeddings = self.embeddings.embed_documents(chunks)
            
            # Store each chunk with its embedding
            for i, (chunk, embedding) in enumerate(zip(chunks, chunk_embeddings)):
                chunk_id = f"doc_{document_id}_chunk_{i}"
                chunk_metadata = {
                    **metadata,
                    "document_id": document_id,
                    "chunk_index": i,
                    "chunk_id": chunk_id
                }
                
                # Create embedding record
                embedding_record = DocumentEmbedding(
                    document_id=document_id,
                    chunk_index=i,
                    chunk_id=chunk_id,
                    content=chunk,
                    embedding_vector=json.dumps(embedding),
                    chunk_metadata=json.dumps(chunk_metadata)
                )
                
                self.db.add(embedding_record)
            
            self.db.commit()
            logger.info(f"Stored {len(chunks)} chunks for document {document_id}")
            
        except Exception as e:
            logger.error(f"Error storing document in vector DB: {str(e)}")
            self.db.rollback()
            raise

    def process_document(self, document_id: int, file_path: str, filename: str) -> Dict[str, Any]:
        """Main document processing pipeline"""
        try:
            # Extract text
            text = self.extract_text_from_pdf(file_path)
            
            if not text.strip():
                raise ValueError("No text could be extracted from the document")
            
            # Classify document
            doc_type, confidence = self.classify_document(text, filename)
            
            # Extract structured data
            structured_data = self.extract_structured_data(text, doc_type)
            
            # Store in vector database
            metadata = {
                "filename": filename,
                "document_type": doc_type.value,
                "classification_confidence": confidence
            }
            self.store_in_vector_db(document_id, text, metadata)
            
            return {
                "extracted_text": text,
                "document_type": doc_type,
                "classification_confidence": confidence,
                "structured_data": structured_data,
                "status": ProcessingStatus.COMPLETED
            }
            
        except Exception as e:
            logger.error(f"Error processing document {document_id}: {str(e)}")
            return {
                "status": ProcessingStatus.FAILED,
                "processing_error": str(e)
            }

    def search_documents(self, query: str, n_results: int = 5) -> Dict[str, Any]:
        """Search documents using semantic similarity with simple cosine similarity"""
        try:
            # Generate embedding for the query
            query_embedding = self.embeddings.embed_query(query)
            
            # Check if embeddings table exists and has data
            try:
                # Get all document embeddings for similarity calculation
                embeddings_query = text("""
                    SELECT 
                        de.content,
                        de.chunk_metadata,
                        de.document_id,
                        de.chunk_index,
                        de.embedding_vector,
                        d.original_filename,
                        d.document_type
                    FROM document_embeddings de
                    JOIN documents d ON de.document_id = d.id
                    WHERE d.status = 'COMPLETED'
                """)
                
                result = self.db.execute(embeddings_query)
            except Exception as db_error:
                logger.warning(f"Embeddings table not accessible: {db_error}")
                # Return empty results if embeddings table doesn't exist
                return {"documents": [[]], "metadatas": [[]], "distances": [[]]}
            
            # Calculate similarities manually
            similarities = []
            for row in result:
                try:
                    # Parse stored embedding
                    stored_embedding = json.loads(row.embedding_vector)
                    
                    # Calculate cosine similarity
                    similarity = self._cosine_similarity(query_embedding, stored_embedding)
                    
                    similarities.append({
                        "content": row.content,
                        "chunk_metadata": row.chunk_metadata,
                        "document_id": row.document_id,
                        "chunk_index": row.chunk_index,
                        "filename": row.original_filename,
                        "document_type": row.document_type,
                        "similarity": similarity,
                        "distance": 1 - similarity  # Convert to distance
                    })
                except Exception as e:
                    logger.warning(f"Error processing embedding: {e}")
                    continue
            
            # Sort by similarity (highest first) and take top n_results
            similarities.sort(key=lambda x: x["similarity"], reverse=True)
            top_results = similarities[:n_results]
            
            # Format results similar to ChromaDB format for compatibility
            documents = []
            metadatas = []
            distances = []
            
            for result in top_results:
                documents.append(result["content"])
                
                # Parse metadata
                try:
                    chunk_meta = json.loads(result["chunk_metadata"]) if result["chunk_metadata"] else {}
                except:
                    chunk_meta = {}
                
                chunk_meta.update({
                    "document_id": result["document_id"],
                    "filename": result["filename"],
                    "document_type": result["document_type"],
                    "chunk_index": result["chunk_index"]
                })
                
                metadatas.append(chunk_meta)
                distances.append(result["distance"])
            
            return {
                "documents": [documents],
                "metadatas": [metadatas], 
                "distances": [distances]
            }
            
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            return {"documents": [[]], "metadatas": [[]], "distances": [[]]}
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        try:
            import numpy as np
            
            # Convert to numpy arrays
            a = np.array(vec1)
            b = np.array(vec2)
            
            # Calculate cosine similarity
            dot_product = np.dot(a, b)
            norm_a = np.linalg.norm(a)
            norm_b = np.linalg.norm(b)
            
            if norm_a == 0 or norm_b == 0:
                return 0.0
            
            return dot_product / (norm_a * norm_b)
        except Exception as e:
            logger.error(f"Error calculating cosine similarity: {e}")
            return 0.0
