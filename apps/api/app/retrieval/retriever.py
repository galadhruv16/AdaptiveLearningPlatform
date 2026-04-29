from dataclasses import dataclass
from typing import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.document_chunk import DocumentChunk
from app.retrieval.embeddings import embed_texts


@dataclass
class RetrievedChunk:
    id: str
    content: str
    score: float
    chunk_index: int
    embedding: list[float]


def _cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    return sum(a * b for a, b in zip(vec_a, vec_b, strict=False))


def _mmr_select(chunks: list[RetrievedChunk], max_chunks: int) -> list[RetrievedChunk]:
    if not chunks or max_chunks <= 0:
        return []

    selected: list[RetrievedChunk] = []
    candidates = chunks[:]
    lambda_weight = settings.rag_mmr_lambda

    while candidates and len(selected) < max_chunks:
        if not selected:
            best = max(candidates, key=lambda item: item.score)
            selected.append(best)
            candidates.remove(best)
            continue

        def mmr_score(item: RetrievedChunk) -> float:
            max_sim = max(_cosine_similarity(item.embedding, sel.embedding) for sel in selected)
            return lambda_weight * item.score - (1.0 - lambda_weight) * max_sim

        best = max(candidates, key=mmr_score)
        selected.append(best)
        candidates.remove(best)

    return selected


def retrieve_chunks(
    db: Session,
    document_id: str,
    queries: Iterable[str],
    top_k: int | None = None,
) -> list[RetrievedChunk]:
    query_list = [q for q in queries if q]
    if not query_list:
        return []

    embeddings = embed_texts(query_list)
    if not embeddings:
        return []

    per_query = max(3, (top_k or settings.rag_top_k) // max(1, len(embeddings)))
    candidates: list[RetrievedChunk] = []

    for query_embedding in embeddings:
        distance_expr = DocumentChunk.embedding.cosine_distance(query_embedding).label("distance")
        stmt = (
            select(DocumentChunk, distance_expr)
            .where(DocumentChunk.document_id == document_id)
            .order_by(distance_expr)
            .limit(per_query * 3)
        )
        rows = db.execute(stmt).all()
        for row, distance in rows:
            score = 1.0 - float(distance)
            if score < settings.rag_min_similarity:
                continue
            candidates.append(
                RetrievedChunk(
                    id=row.id,
                    content=row.content,
                    score=score,
                    chunk_index=row.chunk_index,
                    embedding=row.embedding,
                )
            )

    if not candidates:
        return []

    candidates.sort(key=lambda item: item.score, reverse=True)
    unique: dict[str, RetrievedChunk] = {}
    for item in candidates:
        unique.setdefault(item.id, item)

    selected = _mmr_select(list(unique.values()), top_k or settings.rag_top_k)
    selected.sort(key=lambda item: item.chunk_index)
    return selected
