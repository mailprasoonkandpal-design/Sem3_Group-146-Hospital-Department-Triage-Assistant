import os

from fastapi.testclient import TestClient


def test_chat_api_round_trip(tmp_path, monkeypatch):
    monkeypatch.setenv("TRIAGE_TODAY", "2026-12-03")
    from triage_assistant import api
    from triage_assistant.mock_services import OPDService
    monkeypatch.setattr(api, "_service", OPDService(bookings_path=tmp_path / "b.json"))
    client = TestClient(api.app)

    start = client.post("/session").json()
    sid = start["session_id"]
    assert "triage assistant" in start["reply"]

    r = client.post("/chat", json={"session_id": sid, "message": "I have fever for 2 days, I am 30"}).json()
    assert r["state"]["department"] == "General Medicine"
    assert client.get(f"/session/{sid}").json()["age"] == 30
    assert client.post("/chat", json={"session_id": sid, "message": "  "}).status_code == 400
    assert client.get("/health").json()["status"] == "ok"
