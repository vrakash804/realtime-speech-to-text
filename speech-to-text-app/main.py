"""FastAPI application for the Speech-to-Text web app."""

from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path as FilePath
from typing import List

from fastapi import Depends, FastAPI, HTTPException, Path, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

import models
import schemas
from database import engine, get_db

# Resolve static paths relative to this file so uvicorn works from any working directory
BASE_DIR = FilePath(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup if they do not exist yet."""
    models.Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Speech to Text App", lifespan=lifespan)

# Mount the static directory (useful if additional static assets are added later)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def serve_frontend():
    """Serve the single-page HTML/CSS/JS frontend at the root URL."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    """Verify that the web server and database connection are both healthy."""
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection unavailable.",
        )
    return {"status": "ok", "database": "connected"}


@app.post(
    "/api/transcriptions",
    response_model=schemas.TranscriptionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_transcription(
    payload: schemas.TranscriptionCreate, db: Session = Depends(get_db)
):
    """Save a new transcription with validated text, language, and UTC timestamp."""
    timestamp = payload.created_at or datetime.now(timezone.utc)
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    else:
        timestamp = timestamp.astimezone(timezone.utc)

    record = models.Transcription(
        text=payload.text,
        language=payload.language,
        created_at=timestamp,
    )
    try:
        db.add(record)
        db.commit()
        db.refresh(record)
        return record
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not save transcription due to a database error.",
        )


@app.get("/api/transcriptions", response_model=List[schemas.TranscriptionResponse])
def list_transcriptions(db: Session = Depends(get_db)):
    """Return all saved transcriptions, newest first."""
    try:
        return (
            db.query(models.Transcription)
            .order_by(models.Transcription.created_at.desc(), models.Transcription.id.desc())
            .all()
        )
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not retrieve transcriptions due to a database error.",
        )


@app.put(
    "/api/transcriptions/{transcription_id}",
    response_model=schemas.TranscriptionResponse,
)
def update_transcription(
    payload: schemas.TranscriptionUpdate,
    transcription_id: int = Path(..., ge=1, description="Positive transcription ID"),
    db: Session = Depends(get_db),
):
    """Update an existing transcription's text (and optionally language)."""
    try:
        record = (
            db.query(models.Transcription)
            .filter(models.Transcription.id == transcription_id)
            .first()
        )
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Transcription not found.",
            )

        record.text = payload.text
        if payload.language is not None:
            record.language = payload.language

        db.commit()
        db.refresh(record)
        return record
    except HTTPException:
        raise
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not update transcription due to a database error.",
        )


@app.delete("/api/transcriptions/{transcription_id}")
def delete_transcription(
    transcription_id: int = Path(..., ge=1, description="Positive transcription ID"),
    db: Session = Depends(get_db),
):
    """Delete a saved transcription by ID."""
    try:
        record = (
            db.query(models.Transcription)
            .filter(models.Transcription.id == transcription_id)
            .first()
        )
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Transcription not found.",
            )

        db.delete(record)
        db.commit()
        return {"detail": "Transcription deleted", "id": transcription_id}
    except HTTPException:
        raise
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not delete transcription due to a database error.",
        )
