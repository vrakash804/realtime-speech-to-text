# Real-Time Speech to Text Web App

A full-stack Speech-to-Text web application built with **Python FastAPI**, **SQLite + SQLAlchemy**, and a single plain **HTML/CSS/JavaScript** frontend using the browser's **Web Speech API**.

---

## Features

- **Real-time speech-to-text**: Continuous microphone transcription with live interim results (`SpeechRecognition` with `continuous = true` and `interimResults = true`).
- **Multi-language selector**:
  - `English (en-IN)`
  - `Hindi (hi-IN)`
  - `Hinglish (hi-IN)`
- **Save transcriptions**: Stores transcription text, selected language, and UTC timestamp in SQLite via the REST API.
- **Dashboard CRUD table**: View saved transcriptions (newest first), edit text inline, and delete records with confirmation.
- **Input validation & safety**: Pydantic trims whitespace, rejects empty/whitespace-only inputs, enforces a 10,000-character limit, validates supported languages, uses parameterized ORM queries (preventing SQL injection), and renders output via `textContent` (preventing XSS).

---

## Architecture

```text
Browser (static/index.html)
 ├── Web Speech API (microphone -> live text in browser)
 └── fetch("/api/transcriptions...")
         │
         ▼
FastAPI Backend (speech-to-text-app/main.py)
 ├── Pydantic Schemas (schemas.py)  --> trims & validates payloads
 ├── SQLAlchemy ORM (models.py)     --> maps Transcription model
 └── Database Session (database.py) --> SQLite (or DATABASE_URL env var)
```

- **Frontend (`speech-to-text-app/static/index.html`)**: Single self-contained HTML/CSS/JavaScript page served by FastAPI at `/`.
- **Backend (`speech-to-text-app/main.py`)**: FastAPI app serving the UI, health check, and REST CRUD endpoints.
- **Database (`speech-to-text-app/database.py`, `models.py`)**: Anchors `transcriptions.db` to the application directory by default and supports overriding via the `DATABASE_URL` environment variable.

---

## Installation & Local Setup

1. Move into the application folder:
   ```powershell
   cd speech-to-text-app
   ```

2. Create and activate a virtual environment:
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

3. Install the pinned dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the development server:
   ```bash
   uvicorn main:app --reload
   ```

5. Open `http://127.0.0.1:8000` in **Google Chrome** or **Microsoft Edge** and grant microphone permission when prompted.

---

## API Endpoints

| Method | Endpoint | Description | Success Code |
|---|---|---|---|
| `GET` | `/` | Serves `static/index.html` | `200 OK` |
| `GET` | `/health` | Checks app and database connectivity (`SELECT 1`) | `200 OK` (`503` if DB down) |
| `POST` | `/api/transcriptions` | Validates and saves a new transcription | `201 Created` |
| `GET` | `/api/transcriptions` | Lists all saved transcriptions (newest first) | `200 OK` |
| `PUT` | `/api/transcriptions/{id}` | Updates an existing transcription's text/language | `200 OK` (`404` if missing) |
| `DELETE` | `/api/transcriptions/{id}` | Deletes a transcription by ID | `200 OK` (`404` if missing) |

Validation errors (empty/whitespace-only text, text over 10,000 characters, unsupported language, or invalid path ID) consistently return `422 Unprocessable Entity`.

---

## Cloud Deployment Notes

1. **Start command:** Bind to all interfaces and the platform port:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port $PORT
   ```
2. **Database configuration:** Set the `DATABASE_URL` environment variable (e.g., a managed PostgreSQL URL or a path on a persistent volume). If unset, the app defaults to `sqlite:///.../speech-to-text-app/transcriptions.db`.
3. **HTTPS required:** Browsers require a secure context (`HTTPS` in production, or `localhost` locally) for microphone access and the Web Speech API.
4. **Relative API paths:** The frontend uses relative `/api/...` paths, so no hardcoded `localhost` URLs need to be changed when deploying.

---

## Known Limitations

- **Browser Web Speech API dependency:** Speech recognition runs via the browser's built-in **Web Speech API** (supported reliably in Chrome and Edge, not Firefox) rather than a self-hosted open-source speech recognition model (such as Whisper). An active internet connection is typically required by the browser's speech service.
- **Hinglish transliteration behavior:** Because the Web Speech API does not provide a dedicated Hinglish (`en-hi`) model, `Hinglish (hi-IN)` uses the `hi-IN` recognizer, which may transliterate spoken English words into **Devanagari** script rather than Romanized Hinglish.
- **No authentication, user isolation, or rate limiting:** All visitors share a single transcription history and can view, edit, or delete any saved record. Do not use a public deployment for sensitive or private information. For multi-user production use, add authentication, per-user ownership checks, and rate limiting.
- **SQLite cloud persistence & concurrency:** SQLite only permits one writer at a time and stores data in a local file. On cloud platforms with ephemeral container filesystems (e.g., Render/Railway free tiers without a persistent disk), local `.db` files are reset on restarts or redeploys. Use a mounted persistent volume or PostgreSQL via `DATABASE_URL` for durable cloud storage.
