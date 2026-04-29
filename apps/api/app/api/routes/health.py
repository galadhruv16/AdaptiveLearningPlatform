from fastapi import APIRouter

from app.schemas.common import HealthResponse
from app.db.session import DB_TYPE

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=HealthResponse)
def healthcheck() -> HealthResponse:
    return HealthResponse(status="ok", service="adaptive-learning-api", db_type=DB_TYPE)
