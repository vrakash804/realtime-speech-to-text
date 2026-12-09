# Real-Time Speech to Text

**Live Demo:** https://realtime-speech-to-text-stj0.onrender.com  
**Repository:** https://github.com/vrakash804/realtime-speech-to-text

---

## Project Overview

A full-stack speech-to-text web application built with **Python FastAPI**, **SQLite + SQLAlchemy**, and a single plain **HTML/CSS/JavaScript** frontend. Users can transcribe speech in real time using their browser microphone, review or edit the text, save transcriptions with language metadata and UTC timestamps to SQLite, and manage saved records from a dashboard table.

---

## Quick Start

- **Try online:** Open the [Live Demo](https://realtime-speech-to-text-stj0.onrender.com) in Google Chrome or Microsoft Edge and allow microphone access.
- **Run locally:**
  ```bash
  git clone https://github.com/vrakash804/realtime-speech-to-text.git
  cd realtime-speech-to-text/speech-to-text-app
  pip install -r requirements.txt
  uvicorn main:app --reload
  ```
  Then open `http://127.0.0.1:8000` in Chrome or Edge. See [Local Installation Instructions](#local-installation-instructions) for virtual environment setup.

---

## Features

- **Real-time speech recognition:** Uses the browser Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`) with `continuous = true` and `interimResults = true` to stream live text while speaking.
- **Language selection:** Supports `English (en-IN)`, `Hindi (hi-IN)`, and `Hinglish (hi-IN)`.
- **Saved transcriptions dashboard:** Displays saved records (newest first) with inline **Edit** and confirmation-guarded **Delete** actions, plus real-time case-insensitive text search, combined language filtering (`All Languages`, `English`, `Hindi`, `Hinglish`), a live matching item count, a **Clear Filters** button, and empty/no-match state messages.
- **CSV export:** Click **Download CSV** on the dashboard to export the currently filtered transcriptions (`ID`, `Text`, `Language`, `Created At`) to `transcriptions-YYYY-MM-DD.csv`. Exports use UTF-8 with BOM (for English, Hindi/Devanagari, and Hinglish compatibility in Excel), RFC 4180 quoting for commas/quotes/newlines, and formula-injection sanitization; the button disables automatically when no matching records exist.
- **Input validation & safety:** Pydantic strips whitespace, rejects empty/whitespace-only inputs, enforces a 10,000-character limit on text, and validates supported languages.
- **Security & accessibility:** Uses SQLAlchemy ORM parameterized queries (SQL injection protection), DOM `textContent` rendering (XSS protection), `window.isSecureContext` checks for HTTPS microphone access, a shared-demo notice banner, semantic landmarks, screen-reader labels, ARIA live status/error announcements, `:focus-visible` keyboard focus rings, Escape-to-cancel inline editing, improved text/control contrast, `prefers-reduced-motion` support, and mobile-responsive wrapping.
- **Health monitoring:** `GET /health` verifies both application availability and database connectivity (`SELECT 1`).

---

## Technology Stack

- **Runtime:** Python `3.14.3`
- **Backend:** FastAPI (`0.165.2`), Uvicorn (`0.56.0`), Pydantic (`2.14.4`)
- **Database & ORM:** SQLite (default via standard-library `sqlite3`, or configurable `DATABASE_URL`), SQLAlchemy (`2.1.10`)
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
    ├── requirements-dev.txt           # Testing dependencies (pytest, httpx)
    ├── README.md                      # App-level setup and API reference
    ├── .gitignore
    ├── static/
    │   └── index.html                 # Single-file HTML/CSS/JS frontend
    └── tests/
        ├── conftest.py                # Isolated temporary SQLite fixtures
        └── test_api.py                # Automated FastAPI endpoint & validation tests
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

3. **Install pinned dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the development server:**
   ```bash
   uvicorn main:app --reload
   ```

5. **Open the app:**
   Visit `http://127.0.0.1:8000` in **Google Chrome** or **Microsoft Edge** and grant microphone permission when prompted.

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
3. Configure **Environment Variables**:
   - **Required for matching the verified deployment runtime:**
     ```text
     PYTHON_VERSION=3.14.3
     ```
   - **Optional (`DATABASE_URL`):** If omitted, the app defaults to `speech-to-text-app/transcriptions.db` using SQLite. To connect a **managed PostgreSQL** database instead, setting `DATABASE_URL` alone is not sufficient—you must also add a compatible PostgreSQL driver (such as `psycopg[binary]` or `psycopg2-binary`) to `requirements.txt` and ensure the URL scheme matches the driver (for example, `postgresql+psycopg://...` or `postgresql://...`), because `requirements.txt` currently includes only SQLite support via Python's standard library.
4. Access the deployed site via Render's `https://` URL (browsers require HTTPS for microphone and Web Speech API access).

---

## Testing Information

- **Automated API Test Suite (`pytest`):**
  The `speech-to-text-app/tests/` suite uses `pytest` and FastAPI's `TestClient` against an isolated temporary SQLite database per test (`tests/conftest.py`), so your local `transcriptions.db` data is never modified or deleted.
  - Install testing dependencies and run tests:
    ```bash
    cd speech-to-text-app
    pip install -r requirements-dev.txt
    pytest -v
    ```
  - **Covered test cases (17 tests):**
    - Homepage (`GET /`) and database-backed health check (`GET /health`)
    - Creating, reading (empty list and newest-first ordering), updating, and deleting transcriptions
    - Empty and whitespace-only `text` / `language` validation (`422`) on `POST` and `PUT`
    - Unsupported language validation (`422`) on `POST` and `PUT`
    - 10,000-character boundary acceptance (`201`) and >10,000-character rejection (`422`) on `POST` and `PUT`
    - Nonexistent transcription IDs (`404`) and non-positive IDs (`422`)
- **Manual UI & Speech Testing:** Verified English and Hindi speech recognition, partial Hinglish recognition, all four CRUD operations, empty-input validation in the frontend, and database persistence across page refresh and server restarts.

---

## Troubleshooting

- **Microphone permission denied (`not-allowed` / `service-not-allowed`):**
  - Click the site-settings/lock icon next to the browser address bar and allow **Microphone** access, then reload the page.
  - On Windows/macOS, confirm microphone access is enabled for your browser in system privacy settings.
  - On remote deployments, verify you are visiting the `https://` URL (browsers block microphone access on plain `http://` outside `localhost`).
- **Unsupported browser banner or disabled Start button:**
  - The Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`) is supported in **Google Chrome** and **Microsoft Edge**, and is not supported in Firefox. Use Chrome or Edge for live voice capture, or type and save text manually in any browser.
- **Slow initial load or API timeout on Render:**
  - Render's free tier spins down inactive instances. After idle periods, the first request can take 30–60 seconds while the container wakes up (cold start). Wait briefly and refresh or retry.
- **Saved transcriptions disappear after a Render redeploy or restart:**
  - By default, SQLite writes to `speech-to-text-app/transcriptions.db` on the container's ephemeral disk, which is reset when Render restarts or redeploys a free-tier instance. For persistent cloud storage, attach a paid persistent disk or switch to managed PostgreSQL with `DATABASE_URL` and a PostgreSQL driver in `requirements.txt`.

---

## Known Limitations

- **Browser speech engine dependency:** Speech recognition uses the browser's built-in **Web Speech API** (supported reliably in Chrome and Edge, not Firefox), not a self-hosted model.
- **Hinglish recognition accuracy:** Hinglish (`hi-IN`) relies on the browser's speech recognition service, which may transliterate spoken English words into Devanagari script or vary in mixed-language accuracy.
- **Ephemeral SQLite storage on Render:** SQLite storage on Render's free tier is not guaranteed to persist across instance restarts, sleeps, or redeploys, and SQLite supports only a single writer at a time.
- **Cold-start delays:** Free hosting on Render may experience cold-start delays after periods of inactivity.
- **Shared transcription history:** The public demo uses a single shared transcription table without authentication, user isolation, or rate limiting. Do not submit sensitive or private information.

---

## Future Improvements

- Add user authentication (JWT or session-based) and per-user data isolation.
- Migrate production persistence to a managed PostgreSQL database on Render (with `psycopg` / `psycopg2-binary` and `DATABASE_URL`).
- Integrate a server-side or self-hosted ASR model (such as Whisper) for cross-browser compatibility and improved Hinglish accuracy.
- Add API rate limiting and end-to-end browser tests for microphone UI flows.
