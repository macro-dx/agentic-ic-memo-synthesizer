from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any, AsyncIterator, Dict

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.agents.issuer_data import ISSUER_MAP
from app.agents.orchestrator import build_memo_universe, run_ic_pipeline
from app.config import PROJECT_ROOT, settings
from app.models import CustomMemoRequest
from app.services.thesis_service import synthesize_custom_lens, verify_access_code
from app.store import get_quota, hash_client, init_db, record_usage
from evals.run_evals import run_eval_suite

FRONTEND_DIR = PROJECT_ROOT / "frontend"


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(
    title="Agentic IC Memo & Thesis Synthesizer",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.middleware("http")
async def zero_retention_headers(request: Request, call_next):
    response: Response = await call_next(request)
    response.headers["X-Data-Retention"] = "zero"
    return response


@app.get("/api/health")
def health() -> Dict[str, Any]:
    return {"status": "ok", "service": "agentic-ic-memo-synthesizer"}


@app.get("/api/universe")
def get_universe() -> Dict[str, Any]:
    uni = build_memo_universe()
    uni["evals"] = run_eval_suite()
    return uni


@app.get("/api/memos/{ticker}")
def get_memo(ticker: str) -> Dict[str, Any]:
    sym = ticker.upper()
    if sym not in ISSUER_MAP:
        raise HTTPException(status_code=404, detail=f"Issuer '{sym}' not found.")
    return run_ic_pipeline(sym)


@app.post("/api/synthesize")
def custom_synthesize(req: CustomMemoRequest, request: Request) -> Dict[str, Any]:
    sym = req.ticker.upper()
    if sym not in ISSUER_MAP:
        raise HTTPException(status_code=404, detail=f"Issuer '{sym}' not found.")
    if not verify_access_code(req.access_code):
        raise HTTPException(status_code=403, detail="Invalid access code.")

    client_ip = request.client.host if request.client else "unknown"
    ua = request.headers.get("user-agent", "unknown")
    c_hash = hash_client(client_ip, ua)
    quota = get_quota(c_hash)
    if quota["user_remaining"] <= 0:
        raise HTTPException(status_code=429, detail="Per-user synthesis limit reached (2 max).")
    if quota["global_remaining"] <= 0:
        raise HTTPException(status_code=429, detail="Daily global synthesis cap reached (20/day).")

    memo = run_ic_pipeline(sym)
    res = synthesize_custom_lens(memo, req.lens)
    record_usage(c_hash, sym)
    return {"ticker": sym, **res, "quota": get_quota(c_hash)}


if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
