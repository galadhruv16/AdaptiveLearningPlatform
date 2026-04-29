from datetime import datetime

from pydantic import BaseModel


class QuestionItemResponse(BaseModel):
    question_id: str
    question_text: str
    question_type: str
    bloom_level: str
    difficulty_level: str
    source_summary: str
    answer_outline: str | None = None
    created_at: datetime


class QuestionListResponse(BaseModel):
    run_id: str
    questions: list[QuestionItemResponse]
