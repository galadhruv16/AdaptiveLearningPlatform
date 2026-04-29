import logging
from typing import Iterable

from fastapi import BackgroundTasks
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.providers.llm.base import LLMSettings
from app.providers.llm.factory import get_llm_provider
from app.prompts.rag_prompt import build_retrieval_queries_prompt
from app.retrieval.indexer import index_document
from app.retrieval.retriever import retrieve_chunks
from app.services.document_text_extractor import extract_readable_text
from app.db.session import SessionLocal

logger = logging.getLogger(__name__)


def _normalize_queries(raw: dict | list) -> list[str]:
    if isinstance(raw, list):
        return [str(item).strip() for item in raw if str(item).strip()]
    if isinstance(raw, dict):
        queries = raw.get("queries")
        if isinstance(queries, list):
            return [str(item).strip() for item in queries if str(item).strip()]
    return []


def _build_default_queries(document: Document, question_count: int) -> list[str]:
    preview = (document.processed_text or "")[:800]
    queries = [
        "Key concepts and definitions in the document",
        "Main processes or workflows described",
        "Important comparisons, trade-offs, or decisions",
        "Common pitfalls or misconceptions mentioned",
        "Examples or case studies in the document",
        preview,
    ]
    queries = [q for q in queries if q]
    return queries[: max(3, min(settings.rag_query_count, question_count))]


def build_retrieval_queries(
    document: Document,
    question_count: int,
    difficulty: str,
    bloom_levels: list[str],
    question_types: list[str],
) -> list[str]:
    provider = get_llm_provider()
    prompt = build_retrieval_queries_prompt(
        source_text=document.processed_text or "",
        question_count=question_count,
        difficulty=difficulty,
        bloom_levels=bloom_levels,
        question_types=question_types,
    )
    schema_desc = 'JSON object with a "queries" array of short retrieval queries'

    try:
        raw = provider.generate_structured(prompt, schema_desc, LLMSettings(temperature=0.3, max_tokens=512))
        queries = _normalize_queries(raw)
        if queries:
            return queries[: settings.rag_query_count]
    except Exception as exc:
        logger.warning("Retrieval query generation failed: %s", exc)

    return _build_default_queries(document, question_count)


def build_generation_context(
    db: Session,
    document: Document,
    question_count: int,
    difficulty: str,
    bloom_levels: list[str],
    question_types: list[str],
) -> str:
    if not settings.rag_enabled:
        return document.processed_text or ""

    if not document.processed_text and document.raw_content:
        document.processed_text = extract_readable_text(document.original_filename, document.raw_content)
        db.add(document)
        db.flush()

    chunk_count = db.scalar(
        select(func.count()).select_from(DocumentChunk).where(DocumentChunk.document_id == document.id)
    )
    if not chunk_count:
        index_document(db, document)

    queries = build_retrieval_queries(document, question_count, difficulty, bloom_levels, question_types)
    chunks = retrieve_chunks(db, document.id, queries)
    if not chunks:
        return document.processed_text or ""

    context_parts: list[str] = []
    total_chars = 0
    for idx, chunk in enumerate(chunks, start=1):
        header = f"[Source {idx} | chunk:{chunk.chunk_index} | score:{chunk.score:.2f}]"
        block = f"{header}\n{chunk.content}"
        if total_chars + len(block) > settings.rag_max_context_chars:
            break
        context_parts.append(block)
        total_chars += len(block)

    return "\n\n---\n\n".join(context_parts)


def _index_document_background(document_id: str) -> None:
    db = SessionLocal()
    try:
        document = db.get(Document, document_id)
        if document is None:
            return
        indexed = index_document(db, document)
        logger.info("Indexed document %s with %d chunks", document_id, indexed)
    except Exception as exc:
        logger.warning("Failed to index document %s: %s", document_id, exc)
    finally:
        db.close()


def queue_document_indexing(background_tasks: BackgroundTasks, document_id: str) -> None:
    background_tasks.add_task(_index_document_background, document_id)
