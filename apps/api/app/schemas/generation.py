from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


RunStatus = Literal["QUEUED", "PROCESSING", "COMPLETED", "FAILED"]


class GenerationRequest(BaseModel):
    document_id: str
    question_count: int = Field(ge=1, le=25)
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    bloom_levels: list[str] = Field(default_factory=list)
    question_types: list[str] = Field(default_factory=list)


class GenerationRunResponse(BaseModel):
    run_id: str
    status: RunStatus
    created_at: datetime


class GenerationRunDetailResponse(GenerationRunResponse):
    question_count: int
    difficulty: str
    bloom_levels: list[str]
    question_types: list[str]
    completed_at: datetime | None = None
    failure_reason: str | None = None
