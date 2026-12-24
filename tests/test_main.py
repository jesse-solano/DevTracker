"""HTTP tests for FastAPI session, streak and stats endpoints."""

import database
from fastapi.testclient import TestClient

from main import app


def _client(tmp_path, monkeypatch):
    db_file = tmp_path / "devtracker.db"
    monkeypatch.setattr(database, "DB_PATH", db_file)
    database.init_db(db_file)
    return TestClient(app)


def test_home_page_renders(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Registrar sesión" in response.text


def test_reject_invalid_session(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)
    response = client.post("/api/sessions", json={"topic": "", "minutes": 0})
    assert response.status_code == 400


def test_save_session_and_read_streak(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)
    created = client.post(
        "/api/sessions",
        json={"topic": "listas", "minutes": 30, "notes": "repaso", "date": "2026-10-19"},
    )
    assert created.status_code == 200
    body = created.json()
    assert body["topic"] == "listas"
    assert body["date"] == "2026-10-19"
    assert body["mode"] == "free"
    assert body["notes"] == "repaso"
    assert body["id"] >= 1

    sessions = client.get("/api/sessions")
    assert sessions.status_code == 200
    saved_sessions = sessions.json()["sessions"]
    assert len(saved_sessions) == 1
    assert saved_sessions[0]["mode"] == "free"
    assert saved_sessions[0]["notes"] == "repaso"

    stats = client.get("/api/stats")
    assert stats.status_code == 200
    payload = stats.json()
    assert "streak" in payload
    assert len(payload["weekly_minutes"]) == 7

    streak = client.get("/api/streak")
    assert streak.status_code == 200
    assert "streak" in streak.json()
    assert "current_date" in streak.json()


def test_random_challenge_does_not_expose_answer(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)
    response = client.get("/api/challenge/random")
    assert response.status_code == 200
    challenge = response.json()["challenge"]
    assert {"id", "question", "options"} <= challenge.keys()
    assert "correct" not in challenge
    assert "explanation" not in challenge


def test_incorrect_challenge_answer_does_not_register_session(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)
    response = client.post(
        "/api/challenge/answer",
        data={"challenge_id": 1, "answer": 1, "minutes": 15},
    )
    assert response.status_code == 200
    assert response.json()["correct"] is False
    assert response.json()["session_id"] is None
    assert client.get("/api/sessions").json()["sessions"] == []


def test_correct_challenge_answer_registers_gamified_session(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)
    response = client.post(
        "/api/challenge/answer",
        data={"challenge_id": 1, "answer": 0, "minutes": 15},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["correct"] is True
    assert body["mode"] == "gamified"
    assert body["session_id"] >= 1

    sessions = client.get("/api/sessions").json()["sessions"]
    assert len(sessions) == 1
    assert sessions[0]["mode"] == "gamified"
    assert sessions[0]["topic"] == "Reto de Python #1"
    assert sessions[0]["minutes"] == 15
