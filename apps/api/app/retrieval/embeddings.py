import logging
from typing import Iterable

from sentence_transformers import SentenceTransformer

from app.core.config import settings

logger = logging.getLogger(__name__)

_model: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        logger.info("Loading embedding model: %s", settings.embedding_model)
        _model = SentenceTransformer(settings.embedding_model, device=settings.embedding_device)
    return _model


def embed_texts(texts: Iterable[str]) -> list[list[float]]:
    items = [t for t in texts if t]
    if not items:
        return []

    model = _get_model()
    embeddings = model.encode(
        items,
        batch_size=settings.embedding_batch_size,
        normalize_embeddings=True,
    )
    return [e.tolist() for e in embeddings]


def embed_text(text: str) -> list[float]:
    embeddings = embed_texts([text])
    return embeddings[0] if embeddings else []
