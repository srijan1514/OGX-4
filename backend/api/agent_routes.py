from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.models.user import User
from backend.models.task import Task
from backend.models.agent_session import AgentSession
from backend.models.plan import Plan, PlanStep
from backend.models.checkpoint import Checkpoint
from backend.models.artifact import Artifact, ArtifactRevision
from backend.api.deps import get_current_user, get_optional_current_user
from backend.agents.engine import agent_engine
from backend.schemas.agent import (
    StartSessionRequest,
    StepEditRequest,
    StepLockRequest,
    StepExpandRequest,
    StepReorderRequest,
    StepApprovalRequest,
    ArtifactEditRequest,
    AutonomyUpdateRequest,
)

router = APIRouter(tags=["Agent Execution"])

@router.post("/agent/start")
@router.post("/start")
async def start_agent_session(
    req: StartSessionRequest,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user),
):
    user_id = user.id if user else "guest_user"
    # Ensure guest user exists if unauthenticated
    guest_db = db.query(User).filter(User.id == user_id).first()
    if not guest_db:
        from backend.core.security import hash_password
        guest_db = User(
            id=user_id,
            email=f"{user_id}@vyrox.ai",
            full_name="VYRO-X Guest",
            hashed_password=hash_password("VyroxGuestPass2026!"),
            role="user",
            is_active=True,
        )
        db.add(guest_db)
        db.commit()

    # If task doesn't exist, create it
    task = db.query(Task).filter(Task.id == req.task_id).first()
    if not task:
        # Create a default task on the fly if needed
        task = Task(
            id=req.task_id,
            user_id=user_id,
            title=f"Task {req.task_id}",
            description=req.prompt or f"Execute engineering workflow for {req.task_id}",
            category="Engineering",
            complexity=1.5,
            autonomy_mode=req.autonomy_mode or "balanced",
        )
        db.add(task)
        db.commit()

    session_id = await agent_engine.initialize_session(
        db=db,
        user_id=task.user_id,
        task_id=task.id,
        prompt=req.prompt,
        autonomy_mode=req.autonomy_mode or "balanced",
    )
    # Start execution loop
    agent_engine.start_execution(session_id)

    runtime = agent_engine.runtimes.get(session_id)
    plan = db.query(Plan).filter(Plan.agent_session_id == session_id, Plan.is_active == True).first()
    steps = db.query(PlanStep).filter(PlanStep.plan_id == plan.id).order_by(PlanStep.step_index).all() if plan else []

    return {
        "session_id": session_id,
        "task_id": task.id,
        "status": runtime.status.value if runtime else "RUNNING",
        "autonomy_mode": runtime.autonomy_mode if runtime else "balanced",
        "override_count": 0,
        "require_approval": runtime.require_approval if runtime else False,
        "steps": [
            {
                "step_id": s.step_key,
                "title": s.title,
                "instruction": s.instruction,
                "status": s.status,
                "confidence": s.confidence,
                "locked": s.locked,
            }
            for s in steps
        ],
    }

@router.post("/agent/pause/{session_id}")
@router.post("/pause/{session_id}")
def pause_session(session_id: str):
    agent_engine.pause_session(session_id)
    return {"status": "PAUSED", "session_id": session_id}

@router.post("/agent/interrupt/{session_id}")
@router.post("/interrupt/{session_id}")
def interrupt_session(session_id: str):
    agent_engine.interrupt_session(session_id)
    return {"status": "INTERRUPTED", "session_id": session_id}

@router.post("/agent/resume/{session_id}")
@router.post("/resume/{session_id}")
def resume_session(session_id: str):
    agent_engine.resume_session(session_id)
    return {"status": "RUNNING", "session_id": session_id}

@router.post("/agent/step/approve")
@router.post("/step/approve/{session_id}")
def approve_step(session_id: Optional[str] = None, req: Optional[StepApprovalRequest] = None):
    sess_id = session_id or (req.session_id if req else None)
    step_id = req.step_id if req else "active_step"
    feedback = req.feedback if req else None
    if not sess_id:
        raise HTTPException(status_code=400, detail="Missing session_id")
    agent_engine.approve_step(sess_id, step_id, feedback)
    return {"status": "approved", "session_id": sess_id, "step_id": step_id}

@router.post("/agent/step/reject")
def reject_step(req: StepApprovalRequest):
    agent_engine.reject_step(req.session_id, req.step_id, req.feedback)
    return {"status": "rejected", "session_id": req.session_id, "step_id": req.step_id}

@router.post("/agent/step/edit")
@router.post("/step/edit")
def edit_step(req: StepEditRequest):
    agent_engine.edit_step(req.session_id, req.step_id, req.title, req.instruction)
    runtime = agent_engine.runtimes.get(req.session_id)
    return {
        "status": "ok",
        "session_id": req.session_id,
        "step_id": req.step_id,
        "override_count": runtime.override_count if runtime else 1,
        "require_approval": runtime.require_approval if runtime else False,
    }

@router.post("/agent/step/lock")
@router.post("/step/lock")
def lock_step(req: StepLockRequest):
    agent_engine.lock_step(req.session_id, req.step_id, req.locked)
    return {"status": "ok", "session_id": req.session_id, "step_id": req.step_id, "locked": req.locked}

@router.post("/agent/step/expand")
@router.post("/step/expand")
def expand_step(req: StepExpandRequest, db: Session = Depends(get_db)):
    agent_engine.expand_step(req.session_id, req.step_id)
    plan = db.query(Plan).filter(Plan.agent_session_id == req.session_id, Plan.is_active == True).first()
    total_steps = db.query(PlanStep).filter(PlanStep.plan_id == plan.id).count() if plan else 7
    return {"status": "ok", "session_id": req.session_id, "step_id": req.step_id, "total_steps": total_steps}

@router.post("/agent/step/reorder")
def reorder_steps(req: StepReorderRequest):
    agent_engine.reorder_steps(req.session_id, req.step_ids)
    return {"status": "ok", "session_id": req.session_id}

@router.post("/agent/autonomy")
def update_autonomy(req: AutonomyUpdateRequest):
    agent_engine.update_autonomy_mode(req.session_id, req.mode)
    return {"status": "ok", "session_id": req.session_id, "mode": req.mode}

@router.post("/agent/rollback/{session_id}/{checkpoint_num}")
@router.post("/rollback/{session_id}/{checkpoint_num}")
def rollback_session(session_id: str, checkpoint_num: int):
    success = agent_engine.rollback_session(session_id, checkpoint_num)
    if not success:
        raise HTTPException(status_code=400, detail=f"Checkpoint {checkpoint_num} not found")
    runtime = agent_engine.runtimes.get(session_id)
    return {
        "status": "rolled_back",
        "session_id": session_id,
        "checkpoint_id": checkpoint_num,
        "override_count": runtime.override_count if runtime else 1,
    }

@router.post("/agent/artifact/edit")
@router.post("/artifact/edit")
def edit_artifact(req: ArtifactEditRequest, user: Optional[User] = Depends(get_optional_current_user)):
    user_id = user.id if user else "user"
    agent_engine.edit_artifact(req.session_id, user_id, req.section_id, req.content)
    return {"status": "ok", "session_id": req.session_id, "section_id": req.section_id}

@router.get("/agent/session/{session_id}")
@router.get("/session/{session_id}")
def get_session_details(session_id: str, db: Session = Depends(get_db)):
    s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
    if not s_db:
        raise HTTPException(status_code=404, detail="Session not found")
    plan = db.query(Plan).filter(Plan.agent_session_id == session_id, Plan.is_active == True).first()
    steps = db.query(PlanStep).filter(PlanStep.plan_id == plan.id).order_by(PlanStep.step_index).all() if plan else []
    artifact = db.query(Artifact).filter(Artifact.agent_session_id == session_id).first()
    checkpoints = db.query(Checkpoint).filter(Checkpoint.agent_session_id == session_id).order_by(Checkpoint.checkpoint_num).all()

    runtime = agent_engine.runtimes.get(session_id)

    return {
        "session_id": s_db.id,
        "task_id": s_db.task_id,
        "status": runtime.status.value if runtime else s_db.status,
        "active_step_id": runtime.active_step_id if runtime else s_db.active_step_id,
        "autonomy_mode": runtime.autonomy_mode if runtime else s_db.autonomy_mode,
        "override_count": runtime.override_count if runtime else s_db.override_count,
        "require_approval": runtime.require_approval if runtime else s_db.require_approval,
        "checkpoints_count": len(checkpoints),
        "steps": [
            {
                "step_id": s.step_key,
                "title": s.title,
                "instruction": s.instruction,
                "status": s.status,
                "confidence": s.confidence,
                "locked": s.locked,
                "output_summary": s.output_summary,
            }
            for s in steps
        ],
        "artifact": {
            "title": artifact.title if artifact else "",
            "content": artifact.content if artifact else "",
            "version": artifact.current_version if artifact else 1,
        },
    }

@router.get("/agent/checkpoints/{session_id}")
def get_session_checkpoints(session_id: str, db: Session = Depends(get_db)):
    checkpoints = db.query(Checkpoint).filter(Checkpoint.agent_session_id == session_id).order_by(Checkpoint.checkpoint_num).all()
    return [
        {
            "checkpoint_num": cp.checkpoint_num,
            "status_snapshot": cp.status_snapshot,
            "active_step_id": cp.active_step_id,
            "override_count": cp.override_count,
            "require_approval": cp.require_approval,
            "created_at": cp.created_at.isoformat(),
        }
        for cp in checkpoints
    ]

@router.get("/agent/artifact/{session_id}/export")
def export_artifact(session_id: str, format: str = "markdown", db: Session = Depends(get_db)):
    artifact = db.query(Artifact).filter(Artifact.agent_session_id == session_id).first()
    if not artifact:
        raise HTTPException(status_code=404, detail="Artifact not found")
    
    if format == "markdown" or format == "md":
        return Response(
            content=artifact.content,
            media_type="text/markdown",
            headers={"Content-Disposition": f'attachment; filename="vyrox_artifact_{session_id}.md"'},
        )
    return {"title": artifact.title, "content": artifact.content, "version": artifact.current_version}
