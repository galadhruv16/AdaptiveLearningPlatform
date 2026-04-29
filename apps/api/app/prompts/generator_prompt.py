"""Prompt template for LLM-based question generation."""


def build_generation_prompt(
    source_text: str,
    question_count: int,
    difficulty: str,
    bloom_levels: list[str],
    question_types: list[str],
    subject: str | None = None,
) -> str:
    """Build the prompt that asks the LLM to generate grounded questions.

    The prompt enforces structured JSON output, anti-triviality rules,
    and source-grounding requirements.
    """
    bloom_str = ", ".join(bloom_levels) if bloom_levels else "Analyze, Evaluate, Apply"
    types_str = ", ".join(question_types) if question_types else "Analytical, Application"
    subject_line = f"Subject: {subject}" if subject else ""

    return f"""You are an expert educational assessment designer. Generate exactly {question_count} high-quality subjective questions based ONLY on the source material provided below.

{subject_line}
Difficulty: {difficulty}
Target Bloom's Taxonomy Levels: {bloom_str}
Target Question Types: {types_str}

## Source Material
\"\"\"
{source_text[:12000]}
\"\"\"

## STRICT RULES
1. Every question MUST be grounded in the source material above. Do NOT invent facts or use external knowledge.
    If the source includes labels like "[Source X | chunk:Y]", cite them in grounding_justification.
2. NEVER generate trivial questions like "Define X", "What is X?", or pure fact-recall questions.
3. Questions must require critical thinking: analysis, application, comparison, evaluation, or synthesis.
4. Each question must be different — no duplicates or near-duplicates.
5. Match the requested difficulty level:
   - easy: questions that require understanding and simple application
   - medium: questions requiring analysis, comparison, or multi-step reasoning
   - hard: questions requiring evaluation, synthesis, or complex scenario analysis
6. Distribute questions across the requested Bloom levels and question types.
7. For each question, provide a structured answer outline showing the key points a good answer should cover.

## OUTPUT FORMAT
Respond with a JSON object containing a "questions" array. Each element must have:
- "question_text": the full question (2-4 sentences for scenario/case-based, 1-2 for others)
- "question_type": one of the requested types
- "bloom_level": one of the requested Bloom levels
- "difficulty_level": "{difficulty}"
- "concepts_tested": array of 1-3 key concepts from the source that this question tests
- "answer_outline": a structured outline with 3-5 key points for answering
- "grounding_justification": a brief note on which part of the source material supports this question (include Source IDs)

Generate exactly {question_count} questions."""


def build_answer_outline_prompt(question_text: str, source_text: str) -> str:
    """Build a prompt to generate an answer outline for a specific question."""
    return f"""Based on the source material below, create a structured answer outline for the given question.

## Question
{question_text}

## Source Material
\"\"\"
{source_text[:6000]}
\"\"\"

## Instructions
Create an answer outline with:
1. Key concepts to mention
2. Main arguments or steps
3. Examples or evidence from the source
4. A concluding point

Respond with a JSON object:
{{
  "outline_text": "The structured answer outline as a string with numbered points",
  "key_points": ["point1", "point2", "point3"]
}}"""
