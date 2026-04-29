"""Database session module with automatic fallback.

Tries to connect to the configured PostgreSQL database. If the connection
fails (wrong password, Docker down, etc.) falls back to a local SQLite file
so development can continue without a running PostgreSQL instance.
"""

import logging
import os

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

logger = logging.getLogger(__name__)


def _build_engine():
    """Create the SQLAlchemy engine, trying PostgreSQL first, then SQLite."""
    db_url = settings.database_url

    if db_url and "postgresql" in db_url:
        try:
            engine = create_engine(db_url, future=True, pool_pre_ping=True)
            # Test the connection actually works
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("Connected to PostgreSQL: %s", db_url.split("@")[-1] if "@" in db_url else db_url)
            return engine, "postgresql"
        except Exception as exc:
            if not settings.allow_sqlite_fallback:
                logger.error("PostgreSQL connection failed and fallback disabled: %s", exc)
                raise
            logger.warning("PostgreSQL connection failed: %s — falling back to SQLite", exc)

    # Fallback to SQLite
    storage_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "storage")
    os.makedirs(storage_dir, exist_ok=True)
    sqlite_path = os.path.join(storage_dir, "adaptive_learning.db")
    sqlite_url = f"sqlite:///{sqlite_path}"

    engine = create_engine(sqlite_url, future=True, connect_args={"check_same_thread": False})
    logger.info("Using SQLite database: %s", sqlite_path)
    return engine, "sqlite"


engine, DB_TYPE = _build_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
