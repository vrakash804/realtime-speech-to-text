# Real-Time Speech to Text

**Live Demo:** https://realtime-speech-to-text-stj0.onrender.com  
**Repository:** https://github.com/vrakash804/realtime-speech-to-text

---

## Project Overview

A full-stack speech-to-text web application built with **Python FastAPI**, **SQLite + SQLAlchemy**, and a single plain **HTML/CSS/JavaScript** frontend. Users can transcribe speech in real time using their browser microphone, review or edit the text, save transcriptions with language metadata and timestamps to SQLite, and manage saved records from a dashboard table.

---

## Features

- **Real-time speech recognition:** Uses the browser Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`) with `continuous = true` and `interimResults = true` to stream live text while speaking.
- **Language selection:** Supports `English (en-IN)`, `Hindi (hi-IN)`, and `Hinglish (hi-IN)`.
- **Saved transcriptions dashboard:** Displays saved records (newest first) with inline **Edit** and confirmation-guarded **Delete** actions.
- **Input validation & safety:** Pydantic strips whitespace, rejects empty/whitespace-only inputs, enforces a 10,000-character limit on text, and validates supported languages.
- **Security hygiene:** Uses SQLAlchemy ORM parameterized queries (SQL injection protection), DOM `textContent` rendering (XSS protection), and `window.isSecureContext` checks for HTTPS microphone access.
- **Health monitoring:** `GET /health` verifies both application availability and database connectivity (`SELECT 1`).

---

## Technology Stack

- **Backend:** Python, FastAPI (`0.165.2`), Uvicorn (`0.56.0`), Pydantic (`2.14.4`)
- **Database & ORM:** SQLite (default, or configurable `DATABASE_URL`), SQLAlchemy (`2.1.10`)
- **Frontend:** Plain HTML5, CSS3, Vanilla JavaScript, Browser Web Speech API

---

## System Architecture

```text
Browser (speech-to-text-app/static/index.html)
 ├── Web Speech API (microphone audio -> live interim & final text)
 └── fetch("/api/transcriptions...")
         │
         ▼
FastAPI Application (speech-to-text-app/main.py)
 ├── Pydantic Schemas (schemas.py)  --> trims whitespace & validates payloads
 ├── SQLAlchemy ORM (models.py)     --> Transcription table mapping
 └── DB Session (database.py)       --> SQLite file (or DATABASE_URL env var)
```

FastAPI serves the single-page frontend at `/` and exposes REST API endpoints under `/api/transcriptions`. All frontend API calls use relative paths (`/api/...`), avoiding hardcoded `localhost` URLs.

---

## Project Folder Structure

```text
realtime-speech-to-text/
├── README.md                          # Project documentation
├── .gitignore
└── speech-to-text-app/
    ├── main.py                        # FastAPI app, static serving, and CRUD endpoints
    ├── database.py                    # SQLAlchemy engine, DB path anchoring, and get_db()
    ├── models.py                      # SQLAlchemy Transcription ORM model
    ├── schemas.py                     # Pydantic validation and response schemas
    ├── requirements.txt               # Pinned Python dependencies
    ├── README.md                      # App-level setup and API reference
    ├── .gitignore
    └── static/
        └── index.html                 # Single-file HTML/CSS/JS frontend
```

*(Runtime artifacts such as `transcriptions.db`, `venv/`, and `__pycache__/` are excluded via `.gitignore`.)*

---

## Local Installation Instructions

1. **Clone the repository:**
   ```bash
   git clone https://github.com/vrakash804/realtime-speech-to-text.git
   cd realtime-speech-to-text/speech-to-text-app
   ```

2. **Create and activate a virtual environment:**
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

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the server:**
   ```bash
   uvicorn main:app --reload
   ```

5. **Open the app:**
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

### Example Request (`POST /api/transcriptions`)

```json
{
  "text": "Hello, testing real-time speech recognition.",
  "language": "English (en-IN)"
}
```

---

## Database Schema

Table: `transcriptions` (defined in `speech-to-text-app/models.py`)

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `INTEGER` | Primary Key, Indexed | Auto-incremented row identifier |
| `text` | `TEXT` | `NOT NULL` | Trimmed string, 1 to 10,000 characters |
| `language` | `VARCHAR(50)` | `NOT NULL` | Must be `English (en-IN)`, `Hindi (hi-IN)`, or `Hinglish (hi-IN)` |
| `created_at` | `DATETIME` | `NOT NULL` | Stored in UTC; serialized with UTC timezone (`Z`) in responses |

---

## Render Deployment Instructions

1. Create a new **Web Service** on Render connected to `https://github.com/vrakash804/realtime-speech-to-text`.
2. Configure the service settings:
   - **Root Directory:** `speech-to-text-app`
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path:** `/health`
3. *(Optional)* Set the `DATABASE_URL` environment variable to a managed PostgreSQL instance or persistent disk path if you need durable storage across restarts. If omitted, the app uses `speech-to-text-app/transcriptions.db`.
4. Access the deployed site via Render's `https://` URL (required by browsers for microphone and Web Speech API access).

---

## Testing Information

- **Manual UI & Speech Testing:** Verified English and Hindi speech recognition, partial Hinglish recognition, all four CRUD operations, empty-input validation in the frontend, and database persistence across page refresh and server restarts.
- **Live HTTP Endpoint Verification:** Verified against a running `uvicorn` instance covering:
  - `GET /` (`200 OK`) and `GET /health` (`200 OK` with `{"status": "ok", "database": "connected"}`)
  - Valid `POST` (`201`), `GET` (`200`), `PUT` (`200`), and `DELETE` (`200`) operations, whitespace trimming, and a `10,000`-character boundary `POST`
  - Validation rejection (`422`) for empty text, whitespace-only text, whitespace-only language, unsupported language, oversized text (`10,001` characters), and invalid path ID (`0`)
  - `404 Not Found` for nonexistent IDs
  - SQLite persistence across server restarts and when launching from a different working directory
- **Automated Test Suite:** No standalone `pytest` suite is included in the repository yet.

---

## Known Limitations

- **Browser speech engine dependency:** Speech recognition uses the browser's built-in **Web Speech API** (supported reliably in Chrome and Edge, not Firefox), not a self-hosted model.
- **Hinglish recognition accuracy:** Hinglish (`hi-IN`) relies on the browser's speech recognition service, which may transliterate spoken English words into Devanagari script or vary in mixed-language accuracy.
- **Ephemeral SQLite storage on Render:** SQLite storage on Render's free tier is stored on the container's local filesystem and is not guaranteed to persist across instance restarts, sleeps, or redeploys.
- **Cold-start delays:** Free-tier cloud hosting may experience cold-start delays after periods of inactivity.
- **Shared transcription history:** The public demo uses a single shared transcription table without authentication, user isolation, or rate limiting. Do not submit sensitive or private information.

---

## Future Improvements

- Add user authentication (JWT or session-based) and per-user data isolation.
- Migrate production persistence to a managed PostgreSQL database on Render.
- Integrate a server-side or self-hosted ASR model (such as Whisper) for cross-browser compatibility and improved Hinglish accuracy.
- Add an automated `pytest` test suite and API rate limiting.
