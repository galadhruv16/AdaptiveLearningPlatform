from datetime import datetime

from pydantic import BaseModel


class DocumentUploadResponse(BaseModel):
    document_id: str
    status: str
    uploaded_at: datetime


class DocumentItemResponse(BaseModel):
    document_id: str
    original_filename: str
    status: str
    created_at: datetime


class DocumentListResponse(BaseModel):
    documents: list[DocumentItemResponse]
