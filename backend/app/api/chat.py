import json
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.database import get_db
from app.models.chat import ChatSession, ChatMessage
from app.schemas.chat import ChatRequest, ChatResponse, ChatSessionResponse
from app.services.chat_service import ChatService

router = APIRouter()


@router.post("/", response_model=ChatResponse)
def chat_with_documents(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """Chat with documents using AI"""
    
    try:
        # Create chat service with database session
        chat_service = ChatService(db=db)
        
        # Generate session ID if not provided
        session_id = request.session_id or chat_service.generate_session_id()
        
        # Get or create chat session with proper transaction handling
        session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
        if not session:
            # Generate title for new session
            title = chat_service.get_session_title(request.message)
            session = ChatSession(session_id=session_id, title=title)
            db.add(session)
            db.commit()
            db.refresh(session)
        
        # Generate AI response
        response_data = chat_service.generate_response(request.message, session_id)
        
        # Save user message
        user_message = ChatMessage(
            session_id=session_id,
            message_type="user",
            content=request.message
        )
        db.add(user_message)
        
        # Save AI response
        ai_message = ChatMessage(
            session_id=session_id,
            message_type="assistant",
            content=response_data["message"],
            context_documents=json.dumps(response_data.get("context_documents", []))
        )
        db.add(ai_message)
        
        db.commit()
        
        return ChatResponse(
            message=response_data["message"],
            session_id=session_id,
            context_documents=response_data.get("context_documents"),
            sources=response_data.get("sources")
        )
        
    except Exception as e:
        # Rollback transaction on error
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")


@router.get("/sessions", response_model=List[ChatSessionResponse])
def list_chat_sessions(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List all chat sessions"""
    
    sessions = (
        db.query(ChatSession)
        .order_by(desc(ChatSession.updated_at))
        .offset(skip)
        .limit(limit)
        .all()
    )
    
    return sessions


@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
def get_chat_session(session_id: str, db: Session = Depends(get_db)):
    """Get a specific chat session with messages"""
    
    session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    return session


@router.delete("/sessions/{session_id}")
def delete_chat_session(session_id: str, db: Session = Depends(get_db)):
    """Delete a chat session and all its messages"""
    
    session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    # Delete all messages in the session
    db.query(ChatMessage).filter(ChatMessage.session_id == session_id).delete()
    
    # Delete the session
    db.delete(session)
    db.commit()
    
    return {"message": "Chat session deleted successfully"}
