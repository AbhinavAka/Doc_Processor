import os
import uuid
import asyncio
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.database import get_db, SessionLocal
from app.core.config import settings
from app.models.document import Document, ProcessingStatus
from app.schemas.document import DocumentResponse, DocumentListResponse, DocumentUpdate
from app.services.document_processor import DocumentProcessor

router = APIRouter()


def save_upload_file(upload_file: UploadFile) -> tuple[str, str]:
    """Save uploaded file and return file path and filename"""
    # Generate unique filename
    file_extension = os.path.splitext(upload_file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(settings.UPLOAD_DIRECTORY, unique_filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        content = upload_file.file.read()
        buffer.write(content)
    
    return file_path, unique_filename


def process_document_background(document_id: int, file_path: str, filename: str):
    """Background task to process document"""
    # Create a new database session for the background task
    db = SessionLocal()
    
    try:
        # Update status to processing
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            document.status = ProcessingStatus.PROCESSING
            db.commit()
        
        # Create document processor with database session
        document_processor = DocumentProcessor(db=db)
        
        # Process document
        result = document_processor.process_document(document_id, file_path, filename)
        
        # Update document with results
        if document:
            document.status = result.get("status", ProcessingStatus.FAILED)
            document.extracted_text = result.get("extracted_text")
            document.document_type = result.get("document_type")
            document.classification_confidence = result.get("classification_confidence")
            document.structured_data = result.get("structured_data")
            document.processing_error = result.get("processing_error")
            
            if document.status == ProcessingStatus.COMPLETED:
                from datetime import datetime
                document.processed_at = datetime.utcnow()
            
            db.commit()
            
    except Exception as e:
        logger.error(f"Error processing document {document_id}: {str(e)}")
        # Update document status to failed
        try:
            document = db.query(Document).filter(Document.id == document_id).first()
            if document:
                document.status = ProcessingStatus.FAILED
                document.processing_error = str(e)
                db.commit()
        except Exception as db_error:
            logger.error(f"Error updating document status: {str(db_error)}")
    finally:
        # Always close the database session
        db.close()


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload and process a document"""
    
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    file_extension = os.path.splitext(file.filename)[1].lower()
    if file_extension not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400, 
            detail=f"File type {file_extension} not allowed. Allowed types: {settings.ALLOWED_EXTENSIONS}"
        )
    
    # Check file size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning
    
    if file_size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400, 
            detail=f"File too large. Maximum size: {settings.MAX_FILE_SIZE} bytes"
        )
    
    try:
        # Save file
        file_path, unique_filename = save_upload_file(file)
        
        # Create document record
        document = Document(
            filename=unique_filename,
            original_filename=file.filename,
            file_path=file_path,
            file_size=file_size,
            mime_type=file.content_type or "application/octet-stream",
            status=ProcessingStatus.PENDING
        )
        
        db.add(document)
        db.commit()
        db.refresh(document)
        
        # Start background processing
        background_tasks.add_task(
            process_document_background, 
            document.id, 
            file_path, 
            file.filename
        )
        
        return document
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")


@router.get("/", response_model=DocumentListResponse)
def list_documents(
    skip: int = 0,
    limit: int = 100,
    status: Optional[ProcessingStatus] = None,
    db: Session = Depends(get_db)
):
    """List all documents with optional filtering"""
    
    query = db.query(Document)
    
    if status:
        query = query.filter(Document.status == status)
    
    total = query.count()
    documents = query.order_by(desc(Document.created_at)).offset(skip).limit(limit).all()
    
    return DocumentListResponse(
        documents=documents,
        total=total,
        page=skip // limit + 1,
        size=limit
    )


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int, db: Session = Depends(get_db)):
    """Get a specific document by ID"""
    
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return document


@router.get("/{document_id}/status")
def get_document_status(document_id: int, db: Session = Depends(get_db)):
    """Get document processing status"""
    
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {
        "id": document.id,
        "status": document.status,
        "processing_error": document.processing_error,
        "created_at": document.created_at,
        "processed_at": document.processed_at
    }


@router.delete("/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    """Delete a document"""
    
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Delete file from filesystem
    try:
        if os.path.exists(document.file_path):
            os.remove(document.file_path)
    except Exception as e:
        # Log error but don't fail the deletion
        pass
    
    # Delete from database
    db.delete(document)
    db.commit()
    
    return {"message": "Document deleted successfully"}


@router.post("/search")
def search_documents(query: str, limit: int = 10, db: Session = Depends(get_db)):
    """Search documents using semantic similarity"""
    
    try:
        # Create document processor with database session
        document_processor = DocumentProcessor(db=db)
        results = document_processor.search_documents(query, limit)
        
        if not results or not results.get('documents'):
            return {"results": [], "query": query}
        
        # Format results
        formatted_results = []
        documents = results['documents'][0]
        metadatas = results['metadatas'][0]
        distances = results.get('distances', [[]])[0]
        
        for doc, metadata, distance in zip(documents, metadatas, distances):
            formatted_results.append({
                "content": doc,
                "metadata": metadata,
                "relevance_score": 1 - distance if distance else 1.0
            })
        
        return {
            "results": formatted_results,
            "query": query,
            "total_results": len(formatted_results)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")
