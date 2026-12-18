import sys
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import main  # noqa: E402


@pytest.fixture(autouse=True)
def reset_runtime_state(monkeypatch):
    with main.state.lock:
        main.state.rate_buckets.clear()
        main.state.active_runs = 0
    main.state.agent_runner = main._default_agent_runner
    monkeypatch.setenv("GROQ_API_KEY", "test-groq-key")
    monkeypatch.setenv("CHAT_API_SECRET", "super-secret-token")
    monkeypatch.setenv("RATE_LIMIT_MAX_REQUESTS", "10")
    monkeypatch.setenv("MAX_CONCURRENT_JOBS", "2")
    yield
    main.state.agent_runner = main._default_agent_runner


def test_health_without_keys(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("CHAT_API_SECRET", raising=False)
    client = TestClient(main.app)
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {
        "status": "ok",
        "service": "financebot-api",
        "provider_keys_configured": False,
        "api_secret_configured": False,
    }


def test_chat_requires_secret():
    client = TestClient(main.app)
    resp = client.post("/api/chat", json={"message": "What is NVDA's price?"})
    assert resp.status_code == 401


def test_chat_returns_agent_reply():
    main.state.agent_runner = lambda msg: f"## PRICE QUOTE\nEcho: {msg}"
    client = TestClient(main.app)
    resp = client.post(
        "/api/chat",
        json={"message": "What is NVDA's price?"},
        headers={"X-API-Key": "super-secret-token"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["message"] == "What is NVDA's price?"
    assert "Echo: What is NVDA's price?" in data["reply"]
    assert isinstance(data["duration_seconds"], float)


def test_chat_rate_limit(monkeypatch):
    main.state.agent_runner = lambda msg: "ok"
    monkeypatch.setenv("RATE_LIMIT_MAX_REQUESTS", "1")
    client = TestClient(main.app)

    r1 = client.post(
        "/api/chat",
        json={"message": "hi"},
        headers={"X-API-Key": "super-secret-token"},
    )
    assert r1.status_code == 200

    r2 = client.post(
        "/api/chat",
        json={"message": "hi again"},
        headers={"X-API-Key": "super-secret-token"},
    )
    assert r2.status_code == 429
