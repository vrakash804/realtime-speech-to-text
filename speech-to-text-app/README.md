# Real-Time Speech to Text (`speech-to-text-app`)

**Live Demo:** https://realtime-speech-to-text-stj0.onrender.com  
**Repository:** https://github.com/vrakash804/realtime-speech-to-text

---

## Project Overview

This directory contains the runnable FastAPI backend, SQLAlchemy/SQLite data layer, and single-file frontend (`static/index.html`) for the Real-Time Speech to Text web application.

---

## Features

- **Real-time speech recognition:** Uses the browser Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`) with `continuous = true` and `interimResults = true`.
- **Language selector:** `English (en-IN)`, `Hindi (hi-IN)`, and `Hinglish (hi-IN)`.
- **Saved transcriptions dashboard:** Lists records newest first with inline **Edit** and confirmation-guarded **Delete** buttons, plus real-time case-insensitive search, combined language filtering (`All Languages`, `English`, `Hindi`, `Hinglish`), matching item count, and a **Clear Filters** button.
- **CSV export:** Click **Download CSV** to export the currently filtered rows (`ID`, `Text`, `Language`, `Created At`) to `transcriptions-YYYY-MM-DD.csv` using UTF-8 with BOM (preserving Hindi/Devanagari characters in Excel), RFC 4180 escaping, and formula-injection neutralization. The button disables when no matching records exist.
- **Input validation & safety:** Pydantic strips whitespace, rejects empty/whitespace-only inputs, enforces a 10,000-character limit on text, and validates supported languages.
- **Security, reliability & accessibility:** Parameterized SQLAlchemy ORM queries, DOM `textContent` rendering, transaction rollback on database errors, DB-backed `/health` checks, semantic landmarks, accessible form/button labels, ARIA live announcements, `:focus-visible` keyboard focus indicators, improved contrast, `prefers-reduced-motion` support, and responsive mobile layout.

---

## Technology Stack

- **Backend:** Python, FastAPI (`0.165.2`), Uvicorn (`0.56.0`), Pydantic (`2.14.4`)
- **Database & ORM:** SQLite (default, or `DATABASE_URL`), SQLAlchemy (`2.1.10`)
- **Frontend:** Plain HTML5, CSS3, Vanilla JavaScript, Browser Web Speech API

---

## System Architecture

```text
Browser (static/index.html)
 ├── Web Speech API (microphone audio -> live interim & final text)
 └── fetch("/api/transcriptions...")
         │
         ▼
FastAPI Application (main.py)
 ├── Pydantic Schemas (schemas.py)  --> trims whitespace & validates payloads
 ├── SQLAlchemy ORM (models.py)     --> Transcription table mapping
 └── DB Session (database.py)       --> SQLite file (or DATABASE_URL env var)
```

---

## Project Folder Structure

```text
speech-to-text-app/
├── main.py              # FastAPI app, static file serving, and REST endpoints
├── database.py          # SQLAlchemy engine, anchored SQLite path, and get_db()
├── models.py            # SQLAlchemy Transcription ORM model
├── schemas.py           # Pydantic request/response schemas and validators
├── requirements.txt     # Pinned dependencies
├── requirements-dev.txt # Testing dependencies (pytest, httpx)
├── README.md            # App documentation
├── .gitignore
├── static/
│   └── index.html       # Single-file HTML/CSS/JS frontend
└── tests/
    ├── conftest.py      # Isolated temporary SQLite fixtures
    └── test_api.py      # Automated FastAPI endpoint & validation tests
```

---

## Local Installation Instructions

From inside `speech-to-text-app/`:

1. **Create and activate a virtual environment:**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start the server:**
   ```bash
   uvicorn main:app --reload
   ```

4. **Open the app:**
   Visit `http://127.0.0.1:8000` in **Google Chrome** or **Microsoft Edge** and allow microphone access when prompted.

---

## API Endpoints

| Method | Endpoint | Description | Responses |
|---|---|---|---|
| `GET` | `/` | Serves `static/index.html` | `200 OK` |
| `GET` | `/health` | Checks app and DB connectivity (`SELECT 1`) | `200 OK`, `503 Service Unavailable` |
| `POST` | `/api/transcriptions` | Creates a new transcription (`text`, `language`, optional `created_at`) | `201 Created`, `422 Unprocessable Entity`, `500` |
| `GET` | `/api/transcriptions` | Lists all saved transcriptions (newest first) | `200 OK`, `500` |
| `PUT` | `/api/transcriptions/{id}` | Updates `text` (and optional `language`) for a record (`id >= 1`) | `200 OK`, `404 Not Found`, `422`, `500` |
| `DELETE` | `/api/transcriptions/{id}` | Deletes a record by ID (`id >= 1`) | `200 OK`, `404 Not Found`, `422`, `500` |

---

## Database Schema

Table: `transcriptions` (defined in `models.py`)

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `INTEGER` | Primary Key, Indexed | Auto-incremented row identifier |
| `text` | `TEXT` | `NOT NULL` | Trimmed string, 1 to 10,000 characters |
| `language` | `VARCHAR(50)` | `NOT NULL` | `English (en-IN)`, `Hindi (hi-IN)`, or `Hinglish (hi-IN)` |
| `created_at` | `DATETIME` | `NOT NULL` | Stored in UTC; serialized with UTC timezone (`Z`) |

---

## Render Deployment Instructions

- **Root Directory:** `speech-to-text-app`
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Health Check Path:** `/health`
- **Environment Variables:** Optionally set `DATABASE_URL` for a managed database (defaults to `transcriptions.db` in this directory).

---

## Testing Information

- **Automated API tests (`pytest`):** Uses `pytest` and FastAPI `TestClient` with an isolated temporary SQLite database per test (`tests/conftest.py`), leaving `transcriptions.db` untouched.
  ```bash
  pip install -r requirements-dev.txt
  pytest -v
  ```
- **Manual testing:** Verified English and Hindi speech recognition, partial Hinglish recognition, all CRUD operations, frontend empty-input checks, and persistence across page refresh and server restarts.

---

## Known Limitations

- Speech recognition uses the browser **Web Speech API** (Chrome/Edge), not a self-hosted model.
- Hinglish recognition accuracy depends on the browser's speech recognition service and may transliterate English words into Devanagari.
- SQLite storage on Render's free tier is not guaranteed to persist across instance restarts or redeploys.
- Free hosting may experience cold-start delays after inactivity.
- The public demo uses shared transcription history without authentication or rate limiting; do not save sensitive data.

---

## Future Improvements

- Add user authentication and per-user transcription isolation.
- Use managed PostgreSQL via `DATABASE_URL` for durable cloud storage.
- Add a server-side/self-hosted ASR option (e.g., Whisper) for cross-browser and Hinglish accuracy.
- Add API rate limiting and end-to-end browser tests for microphone UI flows.
