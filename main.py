"""FastAPI server connecting session logic with SQLite persistence."""

from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException, Form
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from database import init_db, insert_session, list_sessions
from logic import (
    calculate_streak,
    local_iso_date,
    summarize_weekly_minutes,
    validate_session_data,
    get_challenge_by_id,
    get_random_challenge,
    check_answer,
    register_session_from_challenge,
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="DevTracker", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


class SessionCreate(BaseModel):
    topic: str
    minutes: int
    notes: str = ""
    date: str | None = Field(default=None, description="Local date AAAA-MM-DD")


def _parse_local_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date().isoformat()
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=400,
            detail="La fecha debe tener el formato local AAAA-MM-DD.",
        )


def _stats_payload():
    current_date = local_iso_date()
    sessions = list_sessions()
    return {
        "current_date": current_date,
        "streak": calculate_streak(sessions, current_date),
        "weekly_minutes": summarize_weekly_minutes(sessions, current_date),
        "sessions": sessions,
    }


@app.get("/")
def home():
    return FileResponse(BASE_DIR / "templates" / "index.html")


@app.post("/api/sessions")
def create_session(payload: SessionCreate):
    if not validate_session_data(payload.topic, payload.minutes):
        raise HTTPException(
            status_code=400,
            detail="El tema no puede estar vacío y los minutos deben ser un entero mayor que 0.",
        )
    session_date = _parse_local_date(payload.date) if payload.date else local_iso_date()
    notes = payload.notes.strip() if payload.notes else ""
    session_id = insert_session(
        session_date,
        payload.topic.strip(),
        payload.minutes,
        mode="free",
        notes=notes,
    )
    return {
        "id": session_id,
        "date": session_date,
        "topic": payload.topic.strip(),
        "minutes": payload.minutes,
        "mode": "free",
        "notes": notes,
        "streak": calculate_streak(list_sessions(), local_iso_date()),
    }


@app.get("/api/sessions")
def get_sessions():
    return {"sessions": list_sessions()}


@app.get("/api/streak")
def get_streak():
    current_date = local_iso_date()
    return {
        "current_date": current_date,
        "streak": calculate_streak(list_sessions(), current_date),
    }


@app.get("/api/stats")
def get_stats():
    return _stats_payload()


@app.get("/api/challenge/random")
def get_random_challenge_endpoint():
    """Return a random challenge without exposing its answer."""
    challenge = get_random_challenge()
    if not challenge:
        raise HTTPException(status_code=404, detail="No hay retos disponibles.")
    public_challenge = {
        key: challenge[key] for key in ("id", "question", "options")
    }
    return {"challenge": public_challenge}


@app.post("/api/challenge/answer")
def submit_challenge_answer(
    challenge_id: int = Form(...),
    answer: int = Form(...),
    minutes: int = Form(15),
):
    """Validate an answer and register a session only when it is correct."""
    challenge = get_challenge_by_id(challenge_id)
    if not challenge:
        raise HTTPException(status_code=404, detail="El reto indicado no existe.")
    if not validate_session_data("Reto de Python", minutes):
        raise HTTPException(
            status_code=400,
            detail="Los minutos deben ser un entero mayor que 0.",
        )

    if not check_answer(challenge, answer):
        return {
            "correct": False,
            "session_id": None,
            "explanation": challenge["explanation"],
            "message": "Respuesta incorrecta. Inténtalo de nuevo.",
        }

    topic = f"Reto de Python #{challenge_id}"
    session_id = register_session_from_challenge(topic=topic, minutes=minutes)
    return {
        "correct": True,
        "session_id": session_id,
        "topic": topic,
        "minutes": minutes,
        "mode": "gamified",
        "explanation": challenge["explanation"],
        "message": "¡Reto completado! Sesión registrada.",
    }
