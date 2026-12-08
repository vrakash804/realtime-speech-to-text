"""Pydantic schemas for request validation and API responses."""

from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

MAX_TEXT_LENGTH = 10_000
SUPPORTED_LANGUAGES = (
    "English (en-IN)",
    "Hindi (hi-IN)",
    "Hinglish (hi-IN)",
)


def _validate_clean_text(value: str) -> str:
    """Strip whitespace and ensure transcription text is non-empty and within limits."""
    if not isinstance(value, str):
        raise ValueError("Transcription text must be a string.")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("Transcription text cannot be empty or whitespace only.")
    if len(cleaned) > MAX_TEXT_LENGTH:
        raise ValueError(
            f"Transcription text cannot exceed {MAX_TEXT_LENGTH} characters."
        )
    return cleaned


def _validate_supported_language(value: str) -> str:
    """Strip whitespace and verify the language matches a supported option."""
    if not isinstance(value, str):
        raise ValueError("Language must be a string.")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("Language cannot be empty.")
    if cleaned not in SUPPORTED_LANGUAGES:
        allowed = ", ".join(SUPPORTED_LANGUAGES)
        raise ValueError(f"Unsupported language '{cleaned}'. Supported values: {allowed}.")
    return cleaned


class TranscriptionCreate(BaseModel):
    """Payload accepted when saving a new transcription."""

    text: str = Field(..., description="Transcribed text (1 to 10,000 characters)")
    language: str = Field(..., description="Selected supported language")
    created_at: Optional[datetime] = Field(
        default=None,
        description="Optional ISO timestamp; server sets current UTC time if omitted",
    )

    @field_validator("text", mode="before")
    @classmethod
    def validate_text(cls, value: str) -> str:
        return _validate_clean_text(value)

    @field_validator("language", mode="before")
    @classmethod
    def validate_language(cls, value: str) -> str:
        return _validate_supported_language(value)


class TranscriptionUpdate(BaseModel):
    """Payload accepted when editing an existing transcription inline."""

    text: str = Field(..., description="Updated transcription text (1 to 10,000 characters)")
    language: Optional[str] = Field(
        default=None, description="Optional updated supported language"
    )

    @field_validator("text", mode="before")
    @classmethod
    def validate_text(cls, value: str) -> str:
        return _validate_clean_text(value)

    @field_validator("language", mode="before")
    @classmethod
    def validate_language(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        return _validate_supported_language(value)


class TranscriptionResponse(BaseModel):
    """Shape of transcription objects returned by the API."""

    id: int
    text: str
    language: str
    created_at: datetime

    @field_validator("created_at", mode="before")
    @classmethod
    def ensure_utc_timezone(cls, value: datetime) -> datetime:
        """SQLite returns naive datetimes; attach UTC so browsers convert to local time accurately."""
        if isinstance(value, datetime) and value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value

    # Allow Pydantic to read fields directly from SQLAlchemy model instances
    model_config = ConfigDict(from_attributes=True)
