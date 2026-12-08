# Speech to Text Web App

A real-time Speech-to-Text web app built with **FastAPI**, **SQLite + SQLAlchemy**, and a single plain **HTML/CSS/JavaScript** frontend (`static/index.html`) using the browser's Web Speech API.

## Features

- **Language selector**: English (`en-IN`), Hindi (`hi-IN`), and Hinglish (`hi-IN`).
- **Live speech recognition**: Continuous microphone capture with interim results displayed in real time.
- **Save to SQLite**: Stores transcribed text, selected language, and timestamp via the FastAPI backend.
- **Dashboard table**: View all saved transcriptions with inline **Edit** and **Delete** actions.

## Setup & Run

1. Open a terminal inside the `speech-to-text-app` folder:
   ```bash
   cd speech-to-text-app
   ```

2. (Recommended) Create and activate a virtual environment:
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

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Start the server:
   ```bash
   uvicorn main:app --reload
   ```

5. Open `http://127.0.0.1:8000` in **Google Chrome** or **Microsoft Edge** (browsers with Web Speech API support) and allow microphone access when prompted.

## API Endpoints

- `GET /` — Serves `static/index.html`
- `GET /health` — Health check (`{"status": "ok"}`)
- `POST /api/transcriptions` — Save a transcription
- `GET /api/transcriptions` — List all saved transcriptions
- `PUT /api/transcriptions/{id}` — Update a transcription by ID
- `DELETE /api/transcriptions/{id}` — Delete a transcription by ID
