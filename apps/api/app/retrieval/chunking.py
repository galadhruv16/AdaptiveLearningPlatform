import re

from app.core.config import settings


_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def chunk_text(text: str, chunk_size: int | None = None, overlap: int | None = None) -> list[str]:
    size = chunk_size or settings.rag_chunk_size
    overlap_size = overlap if overlap is not None else settings.rag_chunk_overlap
    if size <= 0:
        return [text.strip()] if text else []

    overlap_size = max(0, min(overlap_size, size // 2))
    normalized = re.sub(r"\s+", " ", text).strip()
    if len(normalized) <= size:
        return [normalized] if normalized else []

    sentences = _SENTENCE_SPLIT.split(normalized)
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for sentence in sentences:
        if not sentence:
            continue
        sentence_len = len(sentence) + 1
        if current_len + sentence_len > size and current:
            chunk = " ".join(current).strip()
            if chunk:
                chunks.append(chunk)
            if overlap_size > 0 and chunk:
                overlap_text = chunk[-overlap_size:]
                current = [overlap_text]
                current_len = len(overlap_text)
            else:
                current = []
                current_len = 0
        current.append(sentence)
        current_len += sentence_len

    if current:
        chunk = " ".join(current).strip()
        if chunk:
            chunks.append(chunk)

    return [c for c in chunks if c]
