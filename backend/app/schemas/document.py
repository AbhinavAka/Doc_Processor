from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from app.models.document import DocumentType, ProcessingStatus


class DocumentBase(BaseModel):
    filename: str
    document_type: Optional[DocumentType] = None


class DocumentCreate(DocumentBase):
    original_filename: str
    file_path: str
    file_size: int
    mime_type: str


class DocumentUpdate(BaseModel):
    document_type: Optional[DocumentType] = None
    status: Optional[ProcessingStatus] = None
    extracted_text: Optional[str] = None
    structured_data: Optional[Dict[str, Any]] = None
    processing_error: Optional[str] = None


class DocumentResponse(DocumentBase):
    id: int
    original_filename: str
    file_size: int
    mime_type: str
    document_type: DocumentType
    classification_confidence: Optional[str] = None
    status: ProcessingStatus
    processing_error: Optional[str] = None
    extracted_text: Optional[str] = None
    structured_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    processed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]
    total: int
    page: int
    size: int
