from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text
from sqlalchemy.exc import SQLAlchemyError

from app.api.routes.admin import router as admin_router
from app.api.routes.auth import router as auth_router
from app.api.routes.documents import router as documents_router
from app.api.routes.generation import router as generation_router
from app.api.routes.health import router as health_router
from app.api.routes.history import router as history_router
from app.api.routes.questions import router as questions_router
from app.db.base import Base
from app.core.config import settings
from app.db.session import SessionLocal, engine, DB_TYPE
from app.models import AnswerOutline, Document, DocumentChunk, GenerationRun, Question, User
from app.services.security import hash_password

app = FastAPI(title="Adaptive Learning API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    _ensure_pgvector_extension()
    _ = (User, Document, DocumentChunk, GenerationRun, Question, AnswerOutline)
    Base.metadata.create_all(bind=engine)
    _ensure_vector_indexes()
    _ensure_extra_columns()
    _seed_admin_user()


def _ensure_pgvector_extension() -> None:
    if DB_TYPE != "postgresql":
        return

    try:
        with engine.begin() as connection:
            connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    except SQLAlchemyError:
        pass


def _ensure_vector_indexes() -> None:
    if DB_TYPE != "postgresql":
        return

    try:
        with engine.begin() as connection:
            connection.execute(
                text(
                    "CREATE INDEX IF NOT EXISTS idx_document_chunks_embedding "
                    "ON document_chunks USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100)"
                )
            )
    except SQLAlchemyError:
        pass


def _ensure_extra_columns() -> None:
    """Add columns that may not exist yet in older schemas."""
    inspector = inspect(engine)

    document_blob_type = "BYTEA" if DB_TYPE == "postgresql" else "BLOB"

    migration_checks = [
        ("users", "is_admin", "BOOLEAN NOT NULL DEFAULT FALSE"),
        ("documents", "raw_content", f"{document_blob_type}"),
        ("documents", "processed_text", "TEXT"),
        ("generation_runs", "provider_name", "VARCHAR(50)"),
        ("generation_runs", "provider_model", "VARCHAR(100)"),
    ]

    for table_name, column_name, column_type in migration_checks:
        try:
            existing_columns = [col["name"] for col in inspector.get_columns(table_name)]
            if column_name not in existing_columns:
                with engine.begin() as connection:
                    connection.execute(
                        text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}")
                    )
        except (SQLAlchemyError, Exception):
            pass


def _seed_admin_user() -> None:
    if not settings.admin_email or not settings.admin_password:
        return

    from sqlalchemy import select

    db = SessionLocal()
    try:
        user = db.scalar(select(User).where(User.email == settings.admin_email))
        if user is None:
            user = User(
                name="Admin",
                email=settings.admin_email,
                password_hash=hash_password(settings.admin_password),
                is_admin=True,
            )
            db.add(user)
            db.commit()
        else:
            user.is_admin = True
            user.password_hash = hash_password(settings.admin_password)
            db.commit()
    finally:
        db.close()

app.include_router(health_router)
app.include_router(auth_router, prefix="/v1")
app.include_router(documents_router, prefix="/v1")
app.include_router(generation_router, prefix="/v1")
app.include_router(questions_router, prefix="/v1")
app.include_router(history_router, prefix="/v1")
app.include_router(admin_router, prefix="/v1")
