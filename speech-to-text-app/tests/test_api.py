"""API test suite for the Speech-to-Text FastAPI application."""

import pytest


def test_homepage_available(client):
    """GET / should serve the frontend HTML page."""
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Speech to Text" in response.text


def test_health_endpoint(client):
    """GET /health should confirm the app and test database are reachable."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}


def test_create_transcription(client):
    """POST /api/transcriptions should trim whitespace, store the row, and return 201."""
    response = client.post(
        "/api/transcriptions",
        json={
            "text": "   Hello from automated pytest   ",
            "language": "  English (en-IN)  ",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["id"] >= 1
    assert data["text"] == "Hello from automated pytest"
    assert data["language"] == "English (en-IN)"
    assert data["created_at"].endswith(("Z", "+00:00"))


def test_read_transcriptions_empty(client):
    """GET /api/transcriptions should return an empty list on a fresh database."""
    response = client.get("/api/transcriptions")

    assert response.status_code == 200
    assert response.json() == []


def test_read_transcriptions_newest_first(client):
    """GET /api/transcriptions should return saved records sorted newest first."""
    first = client.post(
        "/api/transcriptions",
        json={
            "text": "First recording",
            "language": "Hindi (hi-IN)",
            "created_at": "2026-12-09T10:00:00Z",
        },
    )
    second = client.post(
        "/api/transcriptions",
        json={
            "text": "Second recording",
            "language": "Hinglish (hi-IN)",
            "created_at": "2026-12-09T10:05:00Z",
        },
    )
    assert first.status_code == 201
    assert second.status_code == 201

    response = client.get("/api/transcriptions")
    assert response.status_code == 200
    items = response.json()
    assert len(items) == 2
    assert items[0]["text"] == "Second recording"
    assert items[1]["text"] == "First recording"


def test_update_transcription(client):
    """PUT /api/transcriptions/{id} should update text and language in the database."""
    created = client.post(
        "/api/transcriptions",
        json={"text": "Original text", "language": "English (en-IN)"},
    ).json()

    response = client.put(
        f"/api/transcriptions/{created['id']}",
        json={"text": "  Updated text  ", "language": "Hinglish (hi-IN)"},
    )

    assert response.status_code == 200
    updated = response.json()
    assert updated["id"] == created["id"]
    assert updated["text"] == "Updated text"
    assert updated["language"] == "Hinglish (hi-IN)"

    # Verify the update persisted when reading back
    all_rows = client.get("/api/transcriptions").json()
    assert len(all_rows) == 1
    assert all_rows[0]["text"] == "Updated text"


def test_delete_transcription(client):
    """DELETE /api/transcriptions/{id} should remove the record from the database."""
    created = client.post(
        "/api/transcriptions",
        json={"text": "Temporary note", "language": "Hindi (hi-IN)"},
    ).json()

    delete_response = client.delete(f"/api/transcriptions/{created['id']}")
    assert delete_response.status_code == 200
    assert delete_response.json() == {
        "detail": "Transcription deleted",
        "id": created["id"],
    }

    list_response = client.get("/api/transcriptions")
    assert list_response.status_code == 200
    assert list_response.json() == []


@pytest.mark.parametrize(
    "payload",
    [
        {"text": "", "language": "English (en-IN)"},
        {"text": "   \n\t  ", "language": "English (en-IN)"},
        {"text": "Valid text", "language": ""},
        {"text": "Valid text", "language": "   "},
    ],
)
def test_create_rejects_empty_and_whitespace_inputs(client, payload):
    """POST /api/transcriptions should reject empty or whitespace-only text/language."""
    response = client.post("/api/transcriptions", json=payload)
    assert response.status_code == 422


@pytest.mark.parametrize(
    "payload",
    [
        {"text": ""},
        {"text": "   \t  "},
        {"text": "Valid text", "language": "   "},
    ],
)
def test_update_rejects_empty_and_whitespace_inputs(client, payload):
    """PUT /api/transcriptions/{id} should reject empty or whitespace-only inputs."""
    created = client.post(
        "/api/transcriptions",
        json={"text": "Initial text", "language": "English (en-IN)"},
    ).json()

    response = client.put(f"/api/transcriptions/{created['id']}", json=payload)
    assert response.status_code == 422


def test_unsupported_language_validation(client):
    """Unsupported languages should be rejected with 422 on both POST and PUT."""
    post_response = client.post(
        "/api/transcriptions",
        json={"text": "Bonjour", "language": "French (fr-FR)"},
    )
    assert post_response.status_code == 422

    created = client.post(
        "/api/transcriptions",
        json={"text": "Valid text", "language": "English (en-IN)"},
    ).json()
    put_response = client.put(
        f"/api/transcriptions/{created['id']}",
        json={"text": "Valid text", "language": "German (de-DE)"},
    )
    assert put_response.status_code == 422


def test_text_length_limit_validation(client):
    """Text over 10,000 characters should fail (422); exactly 10,000 should succeed."""
    boundary_response = client.post(
        "/api/transcriptions",
        json={"text": "a" * 10_000, "language": "English (en-IN)"},
    )
    assert boundary_response.status_code == 201
    created_id = boundary_response.json()["id"]

    oversized_post = client.post(
        "/api/transcriptions",
        json={"text": "a" * 10_001, "language": "English (en-IN)"},
    )
    assert oversized_post.status_code == 422

    oversized_put = client.put(
        f"/api/transcriptions/{created_id}",
        json={"text": "b" * 10_001},
    )
    assert oversized_put.status_code == 422


def test_nonexistent_and_invalid_transcription_ids(client):
    """Missing IDs should return 404 and non-positive IDs should return 422."""
    missing_put = client.put(
        "/api/transcriptions/99999",
        json={"text": "Updated text"},
    )
    assert missing_put.status_code == 404

    missing_delete = client.delete("/api/transcriptions/99999")
    assert missing_delete.status_code == 404

    invalid_put = client.put(
        "/api/transcriptions/0",
        json={"text": "Updated text"},
    )
    assert invalid_put.status_code == 422

    invalid_delete = client.delete("/api/transcriptions/-1")
    assert invalid_delete.status_code == 422
