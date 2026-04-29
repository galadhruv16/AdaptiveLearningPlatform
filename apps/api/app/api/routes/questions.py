from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.models.generation_run import GenerationRun
from app.models.question import Question
from app.models.user import User
from app.schemas.question import QuestionItemResponse, QuestionListResponse
from app.services.auth import get_current_user

router = APIRouter(prefix="/questions", tags=["questions"])


@router.get("/{run_id}", response_model=QuestionListResponse)
def list_questions_for_run(
    run_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> QuestionListResponse:
    run = db.get(GenerationRun, run_id)
    if run is None or run.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Generation run not found")

    questions = db.scalars(
        select(Question).where(Question.generation_run_id == run_id).order_by(Question.created_at.asc())
    ).all()

    return QuestionListResponse(
        run_id=run_id,
        questions=[
            QuestionItemResponse(
                question_id=question.id,
                question_text=question.question_text,
                question_type=question.question_type,
                bloom_level=question.bloom_level,
                difficulty_level=question.difficulty_level,
                source_summary=question.source_summary,
                answer_outline=question.answer_outline.outline_text if question.answer_outline else None,
                created_at=question.created_at,
            )
            for question in questions
        ],
    )


@router.get("/item/{question_id}", response_model=QuestionItemResponse)
def get_question_item(
    question_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> QuestionItemResponse:
    question = db.get(Question, question_id)
    if question is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    run = db.get(GenerationRun, question.generation_run_id)
    if run is None or run.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    return QuestionItemResponse(
        question_id=question.id,
        question_text=question.question_text,
        question_type=question.question_type,
        bloom_level=question.bloom_level,
        difficulty_level=question.difficulty_level,
        source_summary=question.source_summary,
        answer_outline=question.answer_outline.outline_text if question.answer_outline else None,
        created_at=question.created_at,
    )
