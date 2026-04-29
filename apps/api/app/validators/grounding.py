"""Grounding validator — checks whether a question is supported by source material."""

import re


def _tokenize(text: str) -> set[str]:
    """Extract meaningful lowercase tokens (3+ chars) from text."""
    tokens = re.findall(r"[A-Za-z][A-Za-z0-9+-]{2,}", text.lower())
    stop_words = {
        "the", "and", "for", "with", "from", "that", "this", "into", "are",
        "was", "were", "been", "being", "have", "has", "had", "does", "did",
        "will", "would", "could", "should", "may", "might", "shall", "can",
        "not", "but", "also", "just", "about", "more", "some", "than",
        "then", "them", "they", "their", "there", "these", "those", "each",
        "which", "what", "when", "where", "how", "why", "who", "all", "any",
        "both", "other", "such", "only", "same", "very", "most", "much",
        "many", "your", "our", "its", "his", "her", "you", "use", "using",
    }
    return {t for t in tokens if t not in stop_words}


def compute_grounding_score(question_text: str, source_text: str) -> float:
    """Return a 0.0-1.0 score indicating how well the question is grounded.

    Score is the fraction of question tokens that appear in the source.
    """
    question_tokens = _tokenize(question_text)
    if not question_tokens:
        return 0.0

    source_tokens = _tokenize(source_text)
    overlap = question_tokens & source_tokens
    return len(overlap) / len(question_tokens)


def is_grounded(question_text: str, source_text: str, threshold: float = 0.25) -> bool:
    """Return True if the question has sufficient grounding in the source."""
    return compute_grounding_score(question_text, source_text) >= threshold
