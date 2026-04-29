from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    service: str
    db_type: str
