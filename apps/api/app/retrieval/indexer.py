import logging
from pathlib import Path
from uuid import uuid4

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.retrieval.chunking import chunk_text
from app.retrieval.embeddings import embed_texts
from app.services.document_text_extractor import extract_readable_text, load_or_extract_document_text

logger = logging.getLogger(__name__)


def index_document(db: Session, document: Document) -> int:
    if not document.processed_text:
        if document.raw_content:
            document.processed_text = extract_readable_text(document.original_filename, document.raw_content)
        else:
            raw_text = load_or_extract_document_text(
                document_id=document.id,
                original_filename=document.original_filename,
                raw_path=Path(document.storage_path),
            )
            document.processed_text = raw_text
        db.add(document)
        db.flush()

    text = document.processed_text or ""
    chunks = chunk_text(text)
    if not chunks:
        logger.warning("No chunks produced for document %s", document.id)
        return 0

    embeddings = embed_texts(chunks)
    if len(embeddings) != len(chunks):
        logger.warning("Embedding mismatch for document %s", document.id)
        return 0

    db.execute(delete(DocumentChunk).where(DocumentChunk.document_id == document.id))

    for index, (chunk, embedding) in enumerate(zip(chunks, embeddings, strict=True)):
        token_count = len(chunk.split())
        db.add(
            DocumentChunk(
                id=str(uuid4()),
                document_id=document.id,
                chunk_index=index,
                content=chunk,
                token_count=token_count,
                embedding=embedding,
            )
        )

    db.commit()
    return len(chunks)
