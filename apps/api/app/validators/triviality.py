"""Triviality validator — rejects shallow definition-only or fact-recall questions."""

import re

# Patterns that indicate trivial / definition-only questions.
_TRIVIAL_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"^\s*what\s+is\s+", re.IGNORECASE),
    re.compile(r"^\s*define\s+", re.IGNORECASE),
    re.compile(r"^\s*list\s+the\s+", re.IGNORECASE),
    re.compile(r"^\s*name\s+the\s+", re.IGNORECASE),
    re.compile(r"^\s*state\s+the\s+definition\s+", re.IGNORECASE),
    re.compile(r"^\s*who\s+(is|was)\s+", re.IGNORECASE),
    re.compile(r"^\s*when\s+(did|was|is)\s+", re.IGNORECASE),
    re.compile(r"^\s*where\s+(is|was)\s+", re.IGNORECASE),
    re.compile(r"^\s*what\s+are\s+the\s+types\s+of\s+", re.IGNORECASE),
    re.compile(r"^\s*give\s+the\s+meaning\s+of\s+", re.IGNORECASE),
]


def is_trivial(question_text: str) -> bool:
    """Return True if the question looks like a trivial recall/definition prompt."""
    text = question_text.strip()

    # Too short to be meaningful
    if len(text) < 20:
        return True

    # Check against known trivial patterns
    for pattern in _TRIVIAL_PATTERNS:
        if pattern.search(text):
            return True

    # Very short questions (single clause) are likely trivial
    word_count = len(text.split())
    if word_count < 6:
        return True

    return False
