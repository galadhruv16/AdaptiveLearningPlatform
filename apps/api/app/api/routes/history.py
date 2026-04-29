from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.models.generation_run import GenerationRun
from app.models.user import User
from app.services.auth import get_current_user

router = APIRouter(prefix="/history", tags=["history"])


@router.get("/runs")
def get_run_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, list[dict[str, str]]]:
    runs = db.scalars(
        select(GenerationRun)
        .where(GenerationRun.user_id == current_user.id)
        .order_by(GenerationRun.created_at.desc())
    ).all()

    return {
        "runs": [
            {
                "run_id": run.id,
                "status": run.status,
                "difficulty": run.difficulty,
                "created_at": run.created_at.isoformat(),
            }
            for run in runs
        ]
    }
