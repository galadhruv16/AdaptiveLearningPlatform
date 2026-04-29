"""Prompt templates for RAG retrieval planning."""


def build_retrieval_queries_prompt(
    source_text: str,
    question_count: int,
    difficulty: str,
    bloom_levels: list[str],
    question_types: list[str],
) -> str:
    bloom_str = ", ".join(bloom_levels) if bloom_levels else "Analyze, Evaluate, Apply"
    types_str = ", ".join(question_types) if question_types else "Analytical, Application"

    return f"""You are planning retrieval queries for a RAG system.

## Source Preview
\"\"\"
{source_text[:6000]}
\"\"\"

## Requirements
- Generate {min(max(3, question_count), 10)} short retrieval queries.
- Queries must cover diverse concepts and sections of the source.
- Align with difficulty: {difficulty}
- Align with Bloom levels: {bloom_str}
- Align with question types: {types_str}

Return a JSON object:
{{
  \"queries\": ["short query 1", "short query 2", "short query 3"]
}}"""
