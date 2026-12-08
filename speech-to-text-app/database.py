"""Database setup for SQLite (or a configured DATABASE_URL) using SQLAlchemy."""

import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Anchor the default SQLite file to this application's directory so the path
# does not change depending on which folder uvicorn is launched from.
BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_DIR / "transcriptions.db"

# Allow overriding the database connection string via an environment variable
# for cloud deployments (for example, PostgreSQL or a mounted persistent disk).
SQLALCHEMY_DATABASE_URL = os.getenv(
    "DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH.as_posix()}"
)

# SQLite-specific options: allow FastAPI worker threads and wait briefly on locks
connect_args = (
    {"check_same_thread": False, "timeout": 15}
    if SQLALCHEMY_DATABASE_URL.startswith("sqlite")
    else {}
)

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args=connect_args)

# Each request gets its own database session from SessionLocal
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class that all SQLAlchemy table models inherit from
Base = declarative_base()


def get_db():
    """Yield a database session per request and always close it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
