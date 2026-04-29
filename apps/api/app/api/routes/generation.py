from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.models.answer_outline import AnswerOutline
from app.models.document import Document
from app.models.generation_run import GenerationRun
from app.models.question import Question
from app.models.user import User
from app.schemas.generation import GenerationRequest, GenerationRunDetailResponse, GenerationRunResponse
from app.services.auth import get_current_user
from app.services.document_text_extractor import extract_readable_text, is_readable_text, load_or_extract_document_text
from app.services.generation_engine import generate_question_payloads
from app.services.rag import build_generation_context

router = APIRouter(prefix="/generation", tags=["generation"])


@router.post("/runs", response_model=GenerationRunResponse)
def create_generation_run(
    payload: GenerationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GenerationRunResponse:
    document = db.get(Document, payload.document_id)
    if document is None or document.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    run_id = str(uuid4())
    created_at = datetime.now(timezone.utc)

    # Determine the provider info for traceability
    try:
        from app.providers.llm.factory import get_llm_provider
        provider = get_llm_provider()
        provider_name = type(provider).__name__
        provider_model = provider.get_model_name()
    except Exception:
        provider_name = "unknown"
        provider_model = "unknown"

    run = GenerationRun(
        id=run_id,
        user_id=current_user.id,
        document_id=payload.document_id,
        status="PROCESSING",
        question_count=payload.question_count,
        difficulty=payload.difficulty,
        bloom_levels=payload.bloom_levels,
        question_types=payload.question_types,
        provider_name=provider_name,
        provider_model=provider_model,
        created_at=created_at,
    )
    db.add(run)
    db.flush()

    # Extract document text
    try:
        if document.processed_text and is_readable_text(document.processed_text):
            raw_text = document.processed_text
        elif document.raw_content:
            raw_text = extract_readable_text(document.original_filename, document.raw_content)
            document.processed_text = raw_text
            db.add(document)
            db.flush()
        else:
            document_path = Path(document.storage_path)
            raw_text = load_or_extract_document_text(
                document_id=document.id,
                original_filename=document.original_filename,
                raw_path=document_path,
            )
            document.processed_text = raw_text
            db.add(document)
            db.flush()

        source_context = build_generation_context(
            db=db,
            document=document,
            question_count=payload.question_count,
            difficulty=payload.difficulty,
            bloom_levels=payload.bloom_levels,
            question_types=payload.question_types,
        )
    except ValueError as exc:
        run.status = "FAILED"
        run.failure_reason = str(exc)
        db.commit()
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))

    # Generate questions via LLM
    try:
        generated = generate_question_payloads(
            raw_text=raw_text,
            question_count=payload.question_count,
            difficulty=payload.difficulty,
            bloom_levels=payload.bloom_levels,
            question_types=payload.question_types,
            source_context=source_context,
        )
    except RuntimeError as exc:
        run.status = "FAILED"
        run.failure_reason = str(exc)
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        )

    # Persist generated questions and answer outlines
    for item in generated:
        question_id = str(uuid4())
        question = Question(
            id=question_id,
            generation_run_id=run_id,
            question_text=item["question_text"],
            question_type=item["question_type"],
            bloom_level=item["bloom_level"],
            difficulty_level=item["difficulty_level"],
            final_status="ACCEPTED",
            source_summary=item.get("source_summary", ""),
        )
        db.add(question)

        outline = AnswerOutline(
            id=str(uuid4()),
            question_id=question_id,
            outline_text=item.get("answer_outline", ""),
        )
        db.add(outline)

    run.status = "COMPLETED"
    run.completed_at = datetime.now(timezone.utc)
    db.commit()

    return GenerationRunResponse(run_id=run_id, status="COMPLETED", created_at=created_at)


@router.get("/runs/{run_id}", response_model=GenerationRunDetailResponse)
def get_generation_run(
    run_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GenerationRunDetailResponse:
    run = db.get(GenerationRun, run_id)
    if run is None or run.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Generation run not found")

    return GenerationRunDetailResponse(
        run_id=run.id,
        status=run.status,
        created_at=run.created_at,
        question_count=run.question_count,
        difficulty=run.difficulty,
        bloom_levels=run.bloom_levels,
        question_types=run.question_types,
        completed_at=run.completed_at,
        failure_reason=run.failure_reason,
    )


@router.get("/runs/{run_id}/status")
def get_generation_run_status(
    run_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    run = db.get(GenerationRun, run_id)
    if run is None or run.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Generation run not found")

    return {"run_id": run.id, "status": run.status}
