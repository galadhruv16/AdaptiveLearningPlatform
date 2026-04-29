from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.models.document import Document
from app.models.user import User
from app.schemas.document import DocumentItemResponse, DocumentListResponse, DocumentUploadResponse
from app.services.auth import get_current_user
from app.services.document_text_extractor import extract_readable_text, get_processed_text_path
from app.services.rag import queue_document_indexing

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DocumentUploadResponse:
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Filename is required")

    document_id = str(uuid4())
    uploads_dir = Path("storage/uploads")
    uploads_dir.mkdir(parents=True, exist_ok=True)

    safe_name = file.filename.replace("/", "_").replace("\\", "_")
    storage_path = uploads_dir / f"{document_id}_{safe_name}"

    content = await file.read()
    try:
        extracted_text = extract_readable_text(file.filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))

    storage_path.write_bytes(content)
    get_processed_text_path(document_id).write_text(extracted_text, encoding="utf-8")

    uploaded_at = datetime.now(timezone.utc)
    document = Document(
        id=document_id,
        user_id=current_user.id,
        original_filename=file.filename,
        storage_path=str(storage_path),
        raw_content=content,
        processed_text=extracted_text,
        upload_status="READY",
        created_at=uploaded_at,
    )
    db.add(document)
    db.commit()

    queue_document_indexing(background_tasks, document.id)

    return DocumentUploadResponse(document_id=document_id, status="UPLOADED", uploaded_at=uploaded_at)


@router.get("", response_model=DocumentListResponse)
def list_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DocumentListResponse:
    documents = db.scalars(
        select(Document).where(Document.user_id == current_user.id).order_by(Document.created_at.desc())
    ).all()

    return DocumentListResponse(
        documents=[
            DocumentItemResponse(
                document_id=document.id,
                original_filename=document.original_filename,
                status=document.upload_status,
                created_at=document.created_at,
            )
            for document in documents
        ]
    )


@router.get("/{document_id}", response_model=DocumentItemResponse)
def get_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DocumentItemResponse:
    document = db.get(Document, document_id)
    if document is None or document.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    return DocumentItemResponse(
        document_id=document.id,
        original_filename=document.original_filename,
        status=document.upload_status,
        created_at=document.created_at,
    )


@router.get("/{document_id}/status")
def get_document_status(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    document = db.get(Document, document_id)
    if document is None or document.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    return {"document_id": document.id, "status": document.upload_status}
