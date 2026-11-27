import asyncio
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import StreamingResponse
from backend.agents.engine import agent_engine
from backend.core.database import SessionLocal
from backend.models.agent_session import AgentSession

router = APIRouter(tags=["Streaming"])

@router.get("/stream/{session_id}")
@router.get("/api/stream/{session_id}")
async def stream_agent_events(session_id: str, request: Request):
    # Ensure session exists in DB
    with SessionLocal() as db:
        s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
        if not s_db:
            raise HTTPException(status_code=404, detail="Session not found")
        task_id = s_db.task_id
        user_id = s_db.user_id
        autonomy_mode = s_db.autonomy_mode

    runtime = agent_engine.get_or_create_runtime(session_id, user_id, task_id, autonomy_mode)
    queue = runtime.register_queue()

    async def event_generator():
        try:
            # Emit immediate initial state
            agent_engine._broadcast_plan(session_id)

            while True:
                if await request.is_disconnected():
                    break
                try:
                    raw_event = await asyncio.wait_for(queue.get(), timeout=2.5)
                    yield raw_event
                except asyncio.TimeoutError:
                    # SSE keepalive
                    yield ": keepalive\n\n"
        except asyncio.CancelledError:
            pass
        finally:
            runtime.unregister_queue(queue)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
