"""Pytest fixtures providing an isolated temporary SQLite database for every test."""

import os
import sys
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Make sure speech-to-text-app/ is on sys.path whether pytest runs from here or repo root
APP_DIR = Path(__file__).resolve().parent.parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

# Set DATABASE_URL to a temporary folder before importing database/main so the
# real transcriptions.db file is never touched during module import or startup.
_startup_temp_dir = tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"] = (
    f"sqlite:///{(Path(_startup_temp_dir.name) / 'startup_test.db').as_posix()}"
)

import models  # noqa: E402
from database import engine as startup_engine, get_db  # noqa: E402
from main import app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def cleanup_startup_db():
    """Dispose the startup engine and remove its temporary folder after all tests finish."""
    yield
    startup_engine.dispose()
    _startup_temp_dir.cleanup()


@pytest.fixture()
def client(tmp_path):
    """Return a FastAPI TestClient wired to a fresh temporary SQLite database."""
    test_db_path = tmp_path / "test_transcriptions.db"
    test_engine = create_engine(
        f"sqlite:///{test_db_path.as_posix()}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=test_engine
    )
    models.Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        test_engine.dispose()
