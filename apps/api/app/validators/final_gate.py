"""Final gate validator — combines all validators into a single accept/reject decision."""

from dataclasses import dataclass

from app.validators.triviality import is_trivial
from app.validators.grounding import is_grounded, compute_grounding_score


@dataclass
class ValidationResult:
    """Result of validating a single question."""

    accepted: bool
    grounding_score: float
    is_trivial: bool
    rejection_reason: str | None = None


def validate_question(
    question_text: str,
    source_text: str,
    grounding_threshold: float = 0.25,
) -> ValidationResult:
    """Run all validators and return a combined result."""

    # Check triviality
    trivial = is_trivial(question_text)
    if trivial:
        return ValidationResult(
            accepted=False,
            grounding_score=0.0,
            is_trivial=True,
            rejection_reason="Question is trivial (definition/recall pattern detected)",
        )

    # Check grounding
    grounding_score = compute_grounding_score(question_text, source_text)
    grounded = grounding_score >= grounding_threshold
    if not grounded:
        return ValidationResult(
            accepted=False,
            grounding_score=grounding_score,
            is_trivial=False,
            rejection_reason=f"Insufficient grounding in source material (score: {grounding_score:.2f})",
        )

    return ValidationResult(
        accepted=True,
        grounding_score=grounding_score,
        is_trivial=False,
    )
