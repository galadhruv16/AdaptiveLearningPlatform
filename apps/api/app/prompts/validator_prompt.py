"""Prompt template for LLM-based question validation."""


def build_validation_prompt(
    question_text: str,
    question_type: str,
    bloom_level: str,
    difficulty: str,
    source_text: str,
) -> str:
    """Build a prompt that asks the LLM to validate a generated question."""
    return f"""You are an expert educational content reviewer. Evaluate the following generated question for quality.

## Question
{question_text}

## Expected Properties
- Question Type: {question_type}
- Bloom Level: {bloom_level}
- Difficulty: {difficulty}

## Source Material (excerpt)
\"\"\"
{source_text[:4000]}
\"\"\"

## Evaluation Criteria
1. **Grounding**: Is the question answerable using ONLY the source material? (0-10)
2. **Non-triviality**: Does it require thinking beyond simple recall? (0-10)
3. **Difficulty match**: Does it match the requested difficulty level? (0-10)
4. **Clarity**: Is the question clear and unambiguous? (0-10)
5. **Type match**: Does it match the requested question type? (0-10)

Respond with a JSON object:
{{
  "grounding_score": <0-10>,
  "triviality_score": <0-10>,
  "difficulty_score": <0-10>,
  "clarity_score": <0-10>,
  "type_match_score": <0-10>,
  "overall_quality": <0-10>,
  "verdict": "ACCEPT" or "REJECT",
  "reason": "Brief explanation if rejected"
}}"""
