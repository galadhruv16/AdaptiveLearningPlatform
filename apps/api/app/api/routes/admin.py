from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.models.document import Document
from app.models.generation_run import GenerationRun
from app.models.question import Question
from app.models.user import User
from app.services.auth import get_current_admin

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/metrics")
def get_metrics(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
) -> dict[str, int]:
    _ = current_user
    users = db.scalar(select(func.count()).select_from(User)) or 0
    documents = db.scalar(select(func.count()).select_from(Document)) or 0
    runs = db.scalar(select(func.count()).select_from(GenerationRun)) or 0
    questions = db.scalar(select(func.count()).select_from(Question)) or 0
    return {
        "users": int(users),
        "documents": int(documents),
        "generation_runs": int(runs),
        "questions": int(questions),
    }
