from dataclasses import dataclass, field
import os
from pathlib import Path
import secrets
import sys
import threading
import time
from typing import Any, Callable

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

BACKEND_DIR = Path(__file__).resolve().parent
REPO_ROOT = BACKEND_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

load_dotenv(REPO_ROOT / ".env", override=False)
load_dotenv(BACKEND_DIR / ".env", override=False)


def _parse_allowed_origins() -> list[str]:
    raw = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000")
    origins = [origin.strip().rstrip("/") for origin in raw.split(",") if origin.strip()]
    return [origin for origin in origins if origin != "*"] or ["http://localhost:3000"]


def _provider_keys_configured() -> bool:
    return bool(os.getenv("GROQ_API_KEY", "").strip())


def _get_int_env(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    try:
        value = int(raw)
        return value if value > 0 else default
    except ValueError:
        return default


def _default_agent_runner(message: str) -> str:
    from agent import run_agent

    return run_agent(message)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)


class ChatResponse(BaseModel):
    message: str
    reply: str
    duration_seconds: float


@dataclass
class _RuntimeState:
    rate_buckets: dict[str, list[float]] = field(default_factory=dict)
    active_runs: int = 0
    lock: threading.Lock = field(default_factory=threading.Lock)
    agent_runner: Callable[[str], str] = _default_agent_runner


state = _RuntimeState()


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _require_api_secret(
    authorization: str | None = Header(default=None),
    x_api_key: str | None = Header(default=None),
) -> None:
    expected = os.getenv("CHAT_API_SECRET", "").strip()
    if not expected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Server endpoint protection is not configured (CHAT_API_SECRET missing).",
        )

    provided = ""
    if authorization and authorization.lower().startswith("bearer "):
        provided = authorization[7:].strip()
    elif x_api_key:
        provided = x_api_key.strip()

    if not provided or not secrets.compare_digest(provided, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized: valid API key required.",
        )


def _enforce_rate_limit(request: Request) -> None:
    max_requests = _get_int_env("RATE_LIMIT_MAX_REQUESTS", 20)
    window_seconds = _get_int_env("RATE_LIMIT_WINDOW_SECONDS", 3600)
    now = time.time()
    ip = _client_ip(request)

    with state.lock:
        timestamps = [ts for ts in state.rate_buckets.get(ip, []) if (now - ts) < window_seconds]
        if len(timestamps) >= max_requests:
            retry_after = max(1, int(window_seconds - (now - timestamps[0])))
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded. Try again in {retry_after} seconds.",
                headers={"Retry-After": str(retry_after)},
            )
        timestamps.append(now)
        state.rate_buckets[ip] = timestamps


def _acquire_run_slot() -> None:
    max_concurrent = _get_int_env("MAX_CONCURRENT_JOBS", 2)
    with state.lock:
        if state.active_runs >= max_concurrent:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="FinanceBot is currently busy with other requests. Please try again shortly.",
            )
        state.active_runs += 1


def _release_run_slot() -> None:
    with state.lock:
        state.active_runs = max(0, state.active_runs - 1)


app = FastAPI(
    title="FinanceBot API",
    description="FastAPI service wrapping the Hybrid Financial Chatbot (Groq + TFT + Risk Engine).",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_parse_allowed_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-API-Key"],
)


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "service": "financebot-api",
        "provider_keys_configured": _provider_keys_configured(),
        "api_secret_configured": bool(os.getenv("CHAT_API_SECRET", "").strip()),
    }


@app.post(
    "/api/chat",
    response_model=ChatResponse,
    dependencies=[Depends(_require_api_secret)],
)
def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    message = payload.message.strip()
    if not message:
        raise HTTPException(
            status_code=422,
            detail="Please enter a message.",
        )

    if not _provider_keys_configured():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="GROQ_API_KEY is not configured on the backend.",
        )

    _enforce_rate_limit(request)
    _acquire_run_slot()
    start = time.perf_counter()
    try:
        reply = state.agent_runner(message)
        duration = round(time.perf_counter() - start, 2)
        return ChatResponse(message=message, reply=reply, duration_seconds=duration)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"FinanceBot failed: {exc}",
        ) from exc
    finally:
        _release_run_slot()
