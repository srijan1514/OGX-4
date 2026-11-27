import os
import sys
import time
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

# Ensure repo root is in sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from baseline.telemetry import log_event
from backend.llm_client import call_llm, CORE_SYSTEM_PROMPT

app = FastAPI(title="Baseline Prompt-and-Wait Chat Service", version="1.0.0")

# CORS requirement: allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

HTML_PATH = Path(__file__).resolve().parent / "index.html"


class StartRequest(BaseModel):
    participant_id: str
    task_id: str


class ChatRequest(BaseModel):
    participant_id: str
    task_id: str
    prompt: str


class CompleteRequest(BaseModel):
    participant_id: str
    task_id: str


@app.get("/", response_class=HTMLResponse)
async def get_index():
    if not HTML_PATH.exists():
        raise HTTPException(status_code=404, detail="index.html not found")
    return HTMLResponse(content=HTML_PATH.read_text(encoding="utf-8"))


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "baseline", "port": 8001}


@app.post("/api/start")
async def api_start(req: StartRequest):
    log_event(
        participant_id=req.participant_id,
        condition="Baseline",
        task_id=req.task_id,
        event_type="task_start",
        metadata=f"Task {req.task_id} initiated in Baseline condition",
    )
    return {"status": "started", "participant_id": req.participant_id, "task_id": req.task_id}


@app.post("/api/chat")
async def api_chat(req: ChatRequest):
    t0 = time.perf_counter()

    # Log prompt_sent
    log_event(
        participant_id=req.participant_id,
        condition="Baseline",
        task_id=req.task_id,
        event_type="prompt_sent",
        metadata=req.prompt[:150],
    )

    try:
        response_text = await call_llm(CORE_SYSTEM_PROMPT, req.prompt)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"LLM generation failed: {exc}")

    latency_ms = (time.perf_counter() - t0) * 1000.0

    # Log response_received with latency_ms
    log_event(
        participant_id=req.participant_id,
        condition="Baseline",
        task_id=req.task_id,
        event_type="response_received",
        latency_ms=latency_ms,
        metadata=response_text[:150],
    )

    return {
        "response": response_text,
        "latency_ms": latency_ms,
    }


@app.post("/api/complete")
async def api_complete(req: CompleteRequest):
    log_event(
        participant_id=req.participant_id,
        condition="Baseline",
        task_id=req.task_id,
        event_type="task_complete",
        metadata=f"Task {req.task_id} marked complete by participant",
    )
    return {"status": "completed", "participant_id": req.participant_id, "task_id": req.task_id}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("baseline.app:app", host="0.0.0.0", port=8001, reload=False)
