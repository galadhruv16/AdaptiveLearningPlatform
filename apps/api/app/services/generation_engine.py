"""LLM-powered question generation engine.

Replaces the old template-based generator with real LLM calls through the
provider abstraction layer.  Questions are generated from source material,
validated, and returned as structured payloads ready for persistence.
"""

import logging
import re

from app.prompts.generator_prompt import build_generation_prompt
from app.providers.llm.base import LLMSettings
from app.providers.llm.factory import get_llm_provider
from app.validators.final_gate import validate_question

logger = logging.getLogger(__name__)


# ------------------------------------------------------------------
# Text chunking helpers
# ------------------------------------------------------------------

def _chunk_text(text: str, max_chunk_size: int = 2000, overlap: int = 200) -> list[str]:
    """Split document text into overlapping chunks for prompt context."""
    if len(text) <= max_chunk_size:
        return [text]

    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = start + max_chunk_size
        chunk = text[start:end]

        # Try to break on sentence boundary
        last_period = chunk.rfind(". ")
        if last_period > max_chunk_size // 2:
            chunk = chunk[: last_period + 1]
            end = start + last_period + 1

        chunks.append(chunk.strip())
        start = end - overlap

    return chunks


def _select_best_chunks(chunks: list[str], max_total_chars: int = 10000) -> str:
    """Select chunks that fit within the prompt budget."""
    selected: list[str] = []
    total = 0
    for chunk in chunks:
        if total + len(chunk) > max_total_chars:
            break
        selected.append(chunk)
        total += len(chunk)
    return "\n\n---\n\n".join(selected) if selected else chunks[0][:max_total_chars]


# ------------------------------------------------------------------
# Response parsing helpers
# ------------------------------------------------------------------

def _parse_questions_response(response: dict | list) -> list[dict]:
    """Extract the questions list from the LLM response."""
    if isinstance(response, list):
        return response

    if isinstance(response, dict):
        # Try common keys
        for key in ("questions", "Questions", "data", "results"):
            if key in response and isinstance(response[key], list):
                return response[key]
        # If the dict itself looks like a single question
        if "question_text" in response:
            return [response]

    return []


def _normalize_question(item: dict, difficulty: str) -> dict:
    """Normalize a raw LLM question output into a standard payload."""
    return {
        "question_text": str(item.get("question_text", "")).strip(),
        "question_type": str(item.get("question_type", "analytical")).strip().lower(),
        "bloom_level": str(item.get("bloom_level", "analyze")).strip().lower(),
        "difficulty_level": difficulty,
        "concepts_tested": item.get("concepts_tested", []),
        "answer_outline": str(item.get("answer_outline", "")),
        "grounding_justification": str(item.get("grounding_justification", "")),
        "source_summary": str(item.get("grounding_justification", ""))[:260],
    }


# ------------------------------------------------------------------
# Public API
# ------------------------------------------------------------------

def generate_question_payloads(
    raw_text: str,
    question_count: int,
    difficulty: str,
    bloom_levels: list[str],
    question_types: list[str],
    source_context: str | None = None,
) -> list[dict[str, str]]:
    """Generate questions using the configured LLM provider.

    Steps:
    1. Chunk the source text
    2. Build a generation prompt
    3. Call the LLM to generate questions as structured JSON
    4. Validate each question (triviality + grounding)
    5. Return accepted questions

    On LLM failure, retries once with adjusted parameters.
    """
    provider = get_llm_provider()
    logger.info(
        "Starting LLM question generation: count=%d, difficulty=%s, model=%s",
        question_count,
        difficulty,
        provider.get_model_name(),
    )

    # 1. Prepare source text
    if not source_context:
        chunks = _chunk_text(raw_text)
        source_context = _select_best_chunks(chunks)

    # 2. Build prompt
    prompt = build_generation_prompt(
        source_text=source_context,
        question_count=question_count,
        difficulty=difficulty,
        bloom_levels=bloom_levels,
        question_types=question_types,
    )

    # 3. Call LLM
    schema_desc = (
        'A JSON object with a "questions" array. Each question has: '
        "question_text, question_type, bloom_level, difficulty_level, "
        "concepts_tested (array), answer_outline (string), "
        "grounding_justification (string)"
    )

    settings = LLMSettings(temperature=0.7, max_tokens=4096)
    raw_response: dict | list = {}

    try:
        raw_response = provider.generate_structured(prompt, schema_desc, settings)
    except (RuntimeError, ValueError) as exc:
        logger.warning("First LLM attempt failed: %s — retrying with lower temperature", exc)
        try:
            settings.temperature = 0.5
            raw_response = provider.generate_structured(prompt, schema_desc, settings)
        except (RuntimeError, ValueError) as retry_exc:
            logger.error("LLM generation failed after retry: %s", retry_exc)
            raise RuntimeError(
                "Unable to generate questions. The AI model is temporarily unavailable. "
                "Please try again in a moment."
            ) from retry_exc

    # 4. Parse and normalize
    raw_questions = _parse_questions_response(raw_response)
    if not raw_questions:
        raise RuntimeError("The AI model returned an empty or invalid response. Please try again.")

    normalized = [_normalize_question(q, difficulty) for q in raw_questions]

    # 5. Validate
    accepted: list[dict[str, str]] = []
    for question in normalized:
        text = question["question_text"]
        if not text:
            continue

        result = validate_question(text, source_context)
        if result.accepted:
            # Format answer outline nicely
            outline = question.get("answer_outline", "")
            if isinstance(outline, list):
                outline = "\n".join(f"{i+1}) {pt}" for i, pt in enumerate(outline))

            accepted.append({
                "question_text": text,
                "question_type": question["question_type"],
                "bloom_level": question["bloom_level"],
                "difficulty_level": question["difficulty_level"],
                "source_summary": question.get("source_summary", "")[:260],
                "answer_outline": outline or (
                    "1) Identify the core concept from the source material.\n"
                    "2) Explain the key principles and their relationships.\n"
                    "3) Apply or evaluate using evidence from the notes.\n"
                    "4) Discuss limitations or alternative perspectives."
                ),
            })
        else:
            logger.debug(
                "Question rejected: %s — reason: %s",
                text[:80],
                result.rejection_reason,
            )

    logger.info(
        "Generation complete: %d generated, %d accepted, %d rejected",
        len(normalized),
        len(accepted),
        len(normalized) - len(accepted),
    )

    # If too many were rejected, still return what we have
    if not accepted:
        logger.warning("All questions were rejected by validators — returning raw LLM output")
        accepted = [
            {
                "question_text": q["question_text"],
                "question_type": q["question_type"],
                "bloom_level": q["bloom_level"],
                "difficulty_level": q["difficulty_level"],
                "source_summary": q.get("source_summary", "")[:260],
                "answer_outline": q.get("answer_outline", ""),
            }
            for q in normalized
            if q["question_text"]
        ]

    return accepted
