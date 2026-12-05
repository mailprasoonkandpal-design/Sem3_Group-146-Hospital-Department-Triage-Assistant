"""HTTP API + minimal web chat UI.

Run:  uvicorn triage_assistant.api:app --reload --port 8000
Then open http://localhost:8000

Endpoints
  POST /chat              {"session_id": optional, "message": str} -> {"session_id", "reply", "state"}
  POST /session           -> new session with greeting
  GET  /session/{id}      -> dialogue state
  POST /debug/outage      -> next mock-service call fails (for demonstrating error handling)
  GET  /bookings          -> all mock OPD tokens
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from . import config
from .dialogue import DialogueManager
from .mock_services import OPDService

app = FastAPI(title="Hospital Department Triage Assistant", version="1.0.0")
_service = OPDService()
_sessions: dict[str, DialogueManager] = {}
UI_PATH = Path(__file__).parent / "static" / "index.html"


class ChatIn(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatOut(BaseModel):
    session_id: str
    reply: str
    state: dict


def _new_session() -> tuple[DialogueManager, str]:
    dm = DialogueManager(service=_service, log_dir=config.LOG_DIR)
    _sessions[dm.state.session_id] = dm
    return dm, dm.greet()


@app.get("/", response_class=HTMLResponse)
def ui() -> str:
    return UI_PATH.read_text(encoding="utf-8")


@app.post("/session", response_model=ChatOut)
def new_session() -> ChatOut:
    dm, greeting = _new_session()
    return ChatOut(session_id=dm.state.session_id, reply=greeting, state=dm.state.snapshot())


@app.post("/chat", response_model=ChatOut)
def chat(body: ChatIn) -> ChatOut:
    if not body.message.strip():
        raise HTTPException(400, "message must not be empty")
    dm = _sessions.get(body.session_id or "")
    if dm is None:
        dm, _ = _new_session()
    reply = dm.handle(body.message)
    # a reset keeps the session id but creates a fresh state object
    _sessions[dm.state.session_id] = dm
    return ChatOut(session_id=dm.state.session_id, reply=reply, state=dm.state.snapshot())


@app.get("/session/{session_id}")
def get_state(session_id: str) -> dict:
    dm = _sessions.get(session_id)
    if dm is None:
        raise HTTPException(404, "unknown session")
    return dm.state.snapshot()


@app.post("/debug/outage")
def outage(calls: int = 1) -> dict:
    _service.simulate_outage(calls)
    return {"next_failing_calls": calls}


@app.get("/bookings")
def bookings() -> list[dict]:
    return _service._load_bookings()


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "today": config.today().isoformat()}
