import asyncio
import copy
import json
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
from sqlalchemy.orm import Session

from backend.core.database import SessionLocal
from backend.models.task import Task
from backend.models.agent_session import AgentSession
from backend.models.plan import Plan, PlanStep
from backend.models.checkpoint import Checkpoint
from backend.models.artifact import Artifact, ArtifactRevision
from backend.models.interaction import ExecutionEvent, HumanInteraction, Approval
from backend.models.evaluation import EvaluationRecord
from backend.agents.state_machine import AgentExecutionState, validate_state_transition
from backend.agents.llm_provider import generate_task_plan, execute_step_generation

class SessionRuntime:
    """In-memory concurrency and real-time coordination runtime for an active agent session."""
    def __init__(self, session_id: str, user_id: str, task_id: str, autonomy_mode: str = "balanced"):
        self.session_id = session_id
        self.user_id = user_id
        self.task_id = task_id
        self.status = AgentExecutionState.CREATED
        self.autonomy_mode = autonomy_mode  # supervised, balanced, high
        self.active_step_id: Optional[str] = None
        self.override_count: int = 0
        self.require_approval: bool = (autonomy_mode == "supervised")
        
        # Concurrency primitives
        self.pause_event = asyncio.Event()
        self.pause_event.set()
        self.approval_event = asyncio.Event()
        self.approval_event.set()
        
        self.worker_task: Optional[asyncio.Task] = None
        self.sse_queues: List[asyncio.Queue] = []
        self.start_time: float = time.perf_counter()

    def register_queue(self) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue()
        self.sse_queues.append(q)
        return q

    def unregister_queue(self, q: asyncio.Queue):
        if q in self.sse_queues:
            self.sse_queues.remove(q)

    def broadcast_sse(self, event_name: str, payload: dict):
        raw_sse = f"event: {event_name}\ndata: {json.dumps(payload, separators=(',', ':'))}\n\n"
        for q in list(self.sse_queues):
            try:
                q.put_nowait(raw_sse)
            except Exception:
                pass


class AgentEngine:
    """Enterprise-grade Stateful Agent Orchestration Engine."""
    def __init__(self):
        self.runtimes: Dict[str, SessionRuntime] = {}

    def get_or_create_runtime(self, session_id: str, user_id: str, task_id: str, autonomy_mode: str = "balanced") -> SessionRuntime:
        if session_id not in self.runtimes:
            runtime = SessionRuntime(session_id, user_id, task_id, autonomy_mode)
            self.runtimes[session_id] = runtime
        return self.runtimes[session_id]

    async def initialize_session(self, db: Session, user_id: str, task_id: str, prompt: Optional[str] = None, autonomy_mode: str = "balanced") -> str:
        task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
        if not task:
            raise ValueError("Task not found")

        # Create AgentSession record in DB
        session_db = AgentSession(
            task_id=task.id,
            user_id=user_id,
            status=AgentExecutionState.CREATED.value,
            autonomy_mode=autonomy_mode,
            require_approval=(autonomy_mode == "supervised"),
            override_count=0,
        )
        db.add(session_db)
        db.commit()
        db.refresh(session_db)

        runtime = self.get_or_create_runtime(session_db.id, user_id, task.id, autonomy_mode)
        runtime.status = AgentExecutionState.PLANNING

        # Generate Plan steps
        task_prompt = prompt or task.description
        steps_data = await generate_task_plan(task_prompt, task.category)

        plan = Plan(agent_session_id=session_db.id, version=1, is_active=True)
        db.add(plan)
        db.commit()
        db.refresh(plan)

        for idx, s in enumerate(steps_data):
            p_step = PlanStep(
                plan_id=plan.id,
                step_key=s.get("step_id", f"step_{idx+1}"),
                step_index=idx,
                title=s.get("title", f"Step {idx+1}"),
                instruction=s.get("instruction", ""),
                status="pending",
                confidence=float(s.get("confidence", 0.85)),
                locked=False,
            )
            db.add(p_step)

        # Create Shared Artifact record
        artifact = Artifact(
            task_id=task.id,
            agent_session_id=session_db.id,
            title=f"Shared Artifact — {task.title}",
            content=f"# {task.title}\n\n*Artifact initialization pending agent execution...*\n",
            current_version=1,
        )
        db.add(artifact)
        db.commit()
        db.refresh(artifact)

        # Initial revision
        rev = ArtifactRevision(
            artifact_id=artifact.id,
            version_num=1,
            content=artifact.content,
            author_type="agent",
            change_summary="Initial artifact created",
        )
        db.add(rev)

        # Checkpoint 0
        self._create_checkpoint(db, session_db.id, checkpoint_num=0)

        # Transition to READY
        runtime.status = AgentExecutionState.READY
        session_db.status = AgentExecutionState.READY.value
        task.status = "IN_PROGRESS"
        db.commit()

        # Log event
        self._log_event(db, session_db.id, None, "task_start", {"task_id": task_id, "prompt": task_prompt})

        return session_db.id

    def start_execution(self, session_id: str):
        runtime = self.runtimes.get(session_id)
        if not runtime:
            raise ValueError("Session runtime not active")
        
        validate_state_transition(runtime.status.value, AgentExecutionState.RUNNING.value)
        runtime.status = AgentExecutionState.RUNNING
        runtime.pause_event.set()
        runtime.approval_event.set()

        # Update DB
        with SessionLocal() as db:
            s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
            if s_db:
                s_db.status = AgentExecutionState.RUNNING.value
                db.commit()

        runtime.worker_task = asyncio.create_task(self._execution_loop(session_id))
        self._broadcast_plan(session_id)

    async def _execution_loop(self, session_id: str):
        runtime = self.runtimes.get(session_id)
        if not runtime:
            return

        try:
            with SessionLocal() as db:
                s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
                if not s_db:
                    return
                plan = db.query(Plan).filter(Plan.agent_session_id == session_id, Plan.is_active == True).first()
                if not plan:
                    return
                task = db.query(Task).filter(Task.id == s_db.task_id).first()
                task_prompt = task.description if task else "Task Execution"
                steps = db.query(PlanStep).filter(PlanStep.plan_id == plan.id).order_by(PlanStep.step_index).all()

            for step in steps:
                # Re-fetch latest step status from DB in case user modified it
                with SessionLocal() as db:
                    cur_step = db.query(PlanStep).filter(PlanStep.id == step.id).first()
                    if cur_step and cur_step.status == "completed":
                        continue  # Skip already completed steps (e.g., after resume)
                    if cur_step and cur_step.status == "skipped":
                        continue

                # Check pause event (user interrupt or paused)
                await runtime.pause_event.wait()

                # Autonomy Mode gating:
                # In supervised mode, ALWAYS wait for approval
                # In balanced mode, wait for approval if confidence < 0.65 or require_approval is set
                needs_approval = (
                    runtime.autonomy_mode == "supervised"
                    or runtime.require_approval
                    or (runtime.autonomy_mode == "balanced" and step.confidence < 0.65)
                )

                if needs_approval:
                    runtime.status = AgentExecutionState.AWAITING_APPROVAL
                    runtime.active_step_id = step.step_key
                    runtime.approval_event.clear()

                    with SessionLocal() as db:
                        s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
                        if s_db:
                            s_db.status = AgentExecutionState.AWAITING_APPROVAL.value
                            s_db.active_step_id = step.step_key
                            db.commit()
                        st = db.query(PlanStep).filter(PlanStep.id == step.id).first()
                        if st:
                            st.status = "paused"
                            db.commit()

                    self._broadcast_plan(session_id)
                    runtime.broadcast_sse("autonomy_mode", {
                        "session_id": session_id,
                        "status": "AWAITING_APPROVAL",
                        "step_id": step.step_key,
                        "step_title": step.title,
                        "reason": f"Human approval required for step '{step.title}' (Mode: {runtime.autonomy_mode}, Confidence: {step.confidence:.2f})",
                    })

                    # Await human approval
                    await runtime.approval_event.wait()
                    await runtime.pause_event.wait()

                # Begin executing step
                runtime.status = AgentExecutionState.RUNNING
                runtime.active_step_id = step.step_key
                with SessionLocal() as db:
                    s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
                    if s_db:
                        s_db.status = AgentExecutionState.RUNNING.value
                        s_db.active_step_id = step.step_key
                    st = db.query(PlanStep).filter(PlanStep.id == step.id).first()
                    if st:
                        st.status = "in_progress"
                    db.commit()
                    self._log_event(db, session_id, step.step_key, "step_start", {"title": step.title})

                self._broadcast_plan(session_id)

                # Generate artifact section if not locked
                with SessionLocal() as db:
                    st = db.query(PlanStep).filter(PlanStep.id == step.id).first()
                    is_locked = st.locked if st else False

                t0 = time.perf_counter()
                if not is_locked:
                    content, is_demo = await execute_step_generation(step.title, step.instruction, task_prompt)
                    gen_latency = (time.perf_counter() - t0) * 1000.0

                    # Save to DB Artifact
                    with SessionLocal() as db:
                        artifact = db.query(Artifact).filter(Artifact.agent_session_id == session_id).first()
                        if artifact:
                            artifact.content += f"\n\n---\n\n## {step.title}\n\n{content}"
                            artifact.current_version += 1
                            rev = ArtifactRevision(
                                artifact_id=artifact.id,
                                version_num=artifact.current_version,
                                content=artifact.content,
                                section_id=step.step_key,
                                author_type="agent",
                                change_summary=f"Agent generated section: {step.title}",
                            )
                            db.add(rev)
                            db.commit()

                            # Emit artifact patch
                            runtime.broadcast_sse("artifact_patch", {
                                "session_id": session_id,
                                "step_id": step.step_key,
                                "section_id": step.step_key,
                                "section_title": step.title,
                                "content": content,
                                "full_content": artifact.content,
                                "is_demo": is_demo,
                                "version": artifact.current_version,
                            })

                        st = db.query(PlanStep).filter(PlanStep.id == step.id).first()
                        if st:
                            st.status = "completed"
                            st.output_summary = content[:200]
                        db.commit()
                        self._log_event(db, session_id, step.step_key, "step_generated", {"latency_ms": gen_latency, "is_demo": is_demo})
                else:
                    # Preserved locked step
                    with SessionLocal() as db:
                        st = db.query(PlanStep).filter(PlanStep.id == step.id).first()
                        if st:
                            st.status = "completed"
                        db.commit()
                        self._log_event(db, session_id, step.step_key, "locked_step_preserved", {"title": step.title})

                # Checkpoint after step completion
                with SessionLocal() as db:
                    cp_id = self._create_checkpoint(db, session_id)

                self._broadcast_plan(session_id)
                await asyncio.sleep(0.4)

            # All steps finished!
            runtime.status = AgentExecutionState.COMPLETED
            runtime.active_step_id = None
            total_duration = time.perf_counter() - runtime.start_time

            with SessionLocal() as db:
                s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
                if s_db:
                    s_db.status = AgentExecutionState.COMPLETED.value
                    s_db.active_step_id = None
                task = db.query(Task).filter(Task.id == runtime.task_id).first()
                if task:
                    task.status = "COMPLETED"

                # Record evaluation entry
                eval_rec = EvaluationRecord(
                    task_id=runtime.task_id,
                    agent_session_id=session_id,
                    user_id=runtime.user_id,
                    condition="VYRO-X",
                    completion_time_sec=total_duration,
                    intervention_count=runtime.override_count,
                    approval_count=db.query(Approval).filter(Approval.agent_session_id == session_id, Approval.decision == "approved").count(),
                    rejection_count=db.query(Approval).filter(Approval.agent_session_id == session_id, Approval.decision == "rejected").count(),
                    rollback_count=db.query(HumanInteraction).filter(HumanInteraction.agent_session_id == session_id, HumanInteraction.interaction_type == "rollback").count(),
                    plan_modification_count=db.query(HumanInteraction).filter(HumanInteraction.agent_session_id == session_id, HumanInteraction.interaction_type == "edit_step").count(),
                    success=True,
                )
                db.add(eval_rec)
                db.commit()
                self._log_event(db, session_id, None, "task_complete", {"duration_sec": total_duration})

            self._broadcast_plan(session_id)
            runtime.broadcast_sse("done", {
                "session_id": session_id,
                "status": "COMPLETED",
                "override_count": runtime.override_count,
                "completion_time_sec": total_duration,
            })

        except asyncio.CancelledError:
            runtime.status = AgentExecutionState.INTERRUPTED
            with SessionLocal() as db:
                s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
                if s_db:
                    s_db.status = AgentExecutionState.INTERRUPTED.value
                    db.commit()
                self._log_event(db, session_id, None, "task_interrupted", {"reason": "Cancelled by user"})
            self._broadcast_plan(session_id)

        except Exception as exc:
            runtime.status = AgentExecutionState.FAILED
            with SessionLocal() as db:
                s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
                if s_db:
                    s_db.status = AgentExecutionState.FAILED.value
                    db.commit()
                self._log_event(db, session_id, None, "error", {"error": str(exc)})
            self._broadcast_plan(session_id)
            runtime.broadcast_sse("error", {"session_id": session_id, "error": str(exc)})

    def pause_session(self, session_id: str):
        runtime = self.runtimes.get(session_id)
        if not runtime:
            raise ValueError("Session runtime not active")
        validate_state_transition(runtime.status.value, AgentExecutionState.PAUSED.value)
        runtime.pause_event.clear()
        runtime.status = AgentExecutionState.PAUSED
        with SessionLocal() as db:
            s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
            if s_db:
                s_db.status = AgentExecutionState.PAUSED.value
                db.commit()
            self._log_interaction(db, session_id, runtime.active_step_id, "pause", {"status": "PAUSED"})
        self._broadcast_plan(session_id)
        runtime.broadcast_sse("interrupt_ack", {"session_id": session_id, "status": "PAUSED"})

    def interrupt_session(self, session_id: str):
        runtime = self.runtimes.get(session_id)
        if not runtime:
            raise ValueError("Session runtime not active")
        validate_state_transition(runtime.status.value, AgentExecutionState.INTERRUPTED.value)
        runtime.pause_event.clear()
        runtime.status = AgentExecutionState.INTERRUPTED
        with SessionLocal() as db:
            s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
            if s_db:
                s_db.status = AgentExecutionState.INTERRUPTED.value
                db.commit()
            self._log_interaction(db, session_id, runtime.active_step_id, "interrupt", {"status": "INTERRUPTED"})
        self._broadcast_plan(session_id)
        runtime.broadcast_sse("interrupt_ack", {"session_id": session_id, "status": "INTERRUPTED"})

    def resume_session(self, session_id: str):
        runtime = self.runtimes.get(session_id)
        if not runtime:
            raise ValueError("Session runtime not active")
        validate_state_transition(runtime.status.value, AgentExecutionState.RUNNING.value)
        runtime.status = AgentExecutionState.RUNNING
        runtime.pause_event.set()
        runtime.approval_event.set()
        with SessionLocal() as db:
            s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
            if s_db:
                s_db.status = AgentExecutionState.RUNNING.value
                db.commit()
            self._log_interaction(db, session_id, runtime.active_step_id, "resume", {"status": "RUNNING"})
        
        # If worker task was not running or cancelled, re-launch
        if runtime.worker_task is None or runtime.worker_task.done():
            runtime.worker_task = asyncio.create_task(self._execution_loop(session_id))
            
        self._broadcast_plan(session_id)

    def approve_step(self, session_id: str, step_id: str, feedback: Optional[str] = None):
        runtime = self.runtimes.get(session_id)
        if not runtime:
            raise ValueError("Session runtime not active")
        with SessionLocal() as db:
            appr = Approval(
                agent_session_id=session_id,
                step_id=step_id,
                decision="approved",
                feedback=feedback,
            )
            db.add(appr)
            db.commit()
            self._log_interaction(db, session_id, step_id, "approve", {"decision": "approved", "feedback": feedback})
        runtime.approval_event.set()
        runtime.pause_event.set()
        runtime.status = AgentExecutionState.RUNNING
        self._broadcast_plan(session_id)

    def reject_step(self, session_id: str, step_id: str, feedback: Optional[str] = None):
        runtime = self.runtimes.get(session_id)
        if not runtime:
            raise ValueError("Session runtime not active")
        with SessionLocal() as db:
            appr = Approval(
                agent_session_id=session_id,
                step_id=step_id,
                decision="rejected",
                feedback=feedback,
            )
            db.add(appr)
            # Rejection marks step failed/paused for human editing
            plan = db.query(Plan).filter(Plan.agent_session_id == session_id, Plan.is_active == True).first()
            if plan:
                step = db.query(PlanStep).filter(PlanStep.plan_id == plan.id, PlanStep.step_key == step_id).first()
                if step:
                    step.status = "paused"
            db.commit()
            self._log_interaction(db, session_id, step_id, "reject", {"decision": "rejected", "feedback": feedback})
        runtime.record_override(reason=f"Rejected step {step_id}: {feedback or ''}")
        self._broadcast_plan(session_id)

    def edit_step(self, session_id: str, step_id: str, title: Optional[str] = None, instruction: Optional[str] = None):
        runtime = self.runtimes.get(session_id)
        with SessionLocal() as db:
            plan = db.query(Plan).filter(Plan.agent_session_id == session_id, Plan.is_active == True).first()
            if not plan:
                raise ValueError("Plan not found")
            step = db.query(PlanStep).filter(PlanStep.plan_id == plan.id, PlanStep.step_key == step_id).first()
            if not step:
                raise ValueError(f"Step {step_id} not found")
            if title is not None:
                step.title = title.strip()
            if instruction is not None:
                step.instruction = instruction.strip()
            db.commit()
            self._log_interaction(db, session_id, step_id, "edit_step", {"title": title, "instruction": instruction})

        if runtime:
            runtime.override_count += 1
            if runtime.override_count >= 2 and runtime.autonomy_mode != "high":
                runtime.require_approval = True
        self._broadcast_plan(session_id)

    def lock_step(self, session_id: str, step_id: str, locked: bool):
        runtime = self.runtimes.get(session_id)
        with SessionLocal() as db:
            plan = db.query(Plan).filter(Plan.agent_session_id == session_id, Plan.is_active == True).first()
            if not plan:
                raise ValueError("Plan not found")
            step = db.query(PlanStep).filter(PlanStep.plan_id == plan.id, PlanStep.step_key == step_id).first()
            if not step:
                raise ValueError(f"Step {step_id} not found")
            step.locked = locked
            db.commit()
            self._log_interaction(db, session_id, step_id, "lock_step", {"locked": locked})
        self._broadcast_plan(session_id)

    def expand_step(self, session_id: str, step_id: str):
        runtime = self.runtimes.get(session_id)
        with SessionLocal() as db:
            plan = db.query(Plan).filter(Plan.agent_session_id == session_id, Plan.is_active == True).first()
            if not plan:
                raise ValueError("Plan not found")
            steps = db.query(PlanStep).filter(PlanStep.plan_id == plan.id).order_by(PlanStep.step_index).all()
            target_idx = next((i for i, s in enumerate(steps) if s.step_key == step_id), -1)
            if target_idx == -1:
                raise ValueError("Step not found")

            # Push following step indices forward by 2
            for s in steps[target_idx + 1:]:
                s.step_index += 2

            parent = steps[target_idx]
            sub1 = PlanStep(
                plan_id=plan.id,
                step_key=f"{step_id}_a",
                step_index=target_idx + 1,
                title=f"{parent.title} (Part 1: Ingress & Validation)",
                instruction=f"Granular execution spec for {parent.instruction[:50]}",
                confidence=0.88,
                status="pending",
                locked=False,
            )
            sub2 = PlanStep(
                plan_id=plan.id,
                step_key=f"{step_id}_b",
                step_index=target_idx + 2,
                title=f"{parent.title} (Part 2: Failover & SLA Verification)",
                instruction="Edge case handling and telemetry verification probes",
                confidence=0.82,
                status="pending",
                locked=False,
            )
            db.add(sub1)
            db.add(sub2)
            db.commit()
            self._log_interaction(db, session_id, step_id, "expand_step", {"sub_steps": [sub1.step_key, sub2.step_key]})

        if runtime:
            runtime.override_count += 1
        self._broadcast_plan(session_id)

    def reorder_steps(self, session_id: str, step_keys: List[str]):
        with SessionLocal() as db:
            plan = db.query(Plan).filter(Plan.agent_session_id == session_id, Plan.is_active == True).first()
            if not plan:
                raise ValueError("Plan not found")
            steps = db.query(PlanStep).filter(PlanStep.plan_id == plan.id).all()
            step_map = {s.step_key: s for s in steps}
            for idx, key in enumerate(step_keys):
                if key in step_map:
                    # Do not reorder locked or completed steps before pending ones safely
                    step_map[key].step_index = idx
            db.commit()
            self._log_interaction(db, session_id, None, "reorder_steps", {"order": step_keys})
        self._broadcast_plan(session_id)

    def rollback_session(self, session_id: str, checkpoint_num: int) -> bool:
        runtime = self.runtimes.get(session_id)
        with SessionLocal() as db:
            cp = db.query(Checkpoint).filter(
                Checkpoint.agent_session_id == session_id,
                Checkpoint.checkpoint_num == checkpoint_num,
            ).first()
            if not cp:
                return False

            status_snapshot = cp.status_snapshot
            active_step_id = cp.active_step_id
            plan_steps_data = json.loads(cp.plan_state_json)
            plan = db.query(Plan).filter(Plan.agent_session_id == session_id, Plan.is_active == True).first()
            if plan:
                # Clear and re-populate steps from snapshot
                db.query(PlanStep).filter(PlanStep.plan_id == plan.id).delete()
                for s_data in plan_steps_data:
                    p_step = PlanStep(
                        plan_id=plan.id,
                        step_key=s_data["step_key"],
                        step_index=s_data["step_index"],
                        title=s_data["title"],
                        instruction=s_data["instruction"],
                        status=s_data["status"],
                        confidence=s_data["confidence"],
                        locked=s_data["locked"],
                        output_summary=s_data.get("output_summary"),
                    )
                    db.add(p_step)

            # Restore artifact snapshot
            artifact = db.query(Artifact).filter(Artifact.agent_session_id == session_id).first()
            if artifact and cp.artifact_state_json:
                art_data = json.loads(cp.artifact_state_json)
                artifact.content = art_data.get("content", artifact.content)
                artifact.current_version += 1
                rev = ArtifactRevision(
                    artifact_id=artifact.id,
                    version_num=artifact.current_version,
                    content=artifact.content,
                    author_type="hybrid",
                    change_summary=f"Rolled back to checkpoint #{checkpoint_num}",
                )
                db.add(rev)

            # Update session state in DB
            s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
            if s_db:
                s_db.status = status_snapshot
                s_db.active_step_id = active_step_id
                s_db.override_count = cp.override_count + 1
            db.commit()
            self._log_interaction(db, session_id, None, "rollback", {"checkpoint_num": checkpoint_num})

        if runtime:
            try:
                runtime.status = AgentExecutionState(status_snapshot)
            except Exception:
                runtime.status = AgentExecutionState.PAUSED
            runtime.active_step_id = active_step_id
            runtime.override_count += 1
            runtime.pause_event.set()

        self._broadcast_plan(session_id)
        return True

    def edit_artifact(self, session_id: str, user_id: str, section_id: str, new_content: str):
        runtime = self.runtimes.get(session_id)
        with SessionLocal() as db:
            artifact = db.query(Artifact).filter(Artifact.agent_session_id == session_id).first()
            if not artifact:
                raise ValueError("Artifact not found")
            artifact.content = new_content
            artifact.current_version += 1
            new_version = artifact.current_version
            rev = ArtifactRevision(
                artifact_id=artifact.id,
                version_num=new_version,
                content=new_content,
                section_id=section_id,
                author_type="user",
                author_id=user_id,
                change_summary=f"User edited section: {section_id}",
            )
            db.add(rev)
            db.commit()
            self._log_interaction(db, session_id, section_id, "edit_artifact", {"version": new_version})

        if runtime:
            runtime.override_count += 1
            runtime.broadcast_sse("artifact_patch", {
                "session_id": session_id,
                "step_id": section_id,
                "section_id": section_id,
                "section_title": "User Edit",
                "content": new_content,
                "full_content": new_content,
                "author_type": "user",
                "version": new_version,
            })
        self._broadcast_plan(session_id)

    def update_autonomy_mode(self, session_id: str, mode: str):
        if mode not in ["supervised", "balanced", "high"]:
            raise ValueError(f"Invalid autonomy mode: {mode}")
        runtime = self.runtimes.get(session_id)
        if runtime:
            runtime.autonomy_mode = mode
            runtime.require_approval = (mode == "supervised")
        with SessionLocal() as db:
            s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
            if s_db:
                s_db.autonomy_mode = mode
                s_db.require_approval = (mode == "supervised")
                db.commit()
            self._log_interaction(db, session_id, None, "autonomy_mode_change", {"mode": mode})
        self._broadcast_plan(session_id)

    def _create_checkpoint(self, db: Session, session_id: str, checkpoint_num: Optional[int] = None) -> int:
        runtime = self.runtimes.get(session_id)
        s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
        plan = db.query(Plan).filter(Plan.agent_session_id == session_id, Plan.is_active == True).first()
        steps = db.query(PlanStep).filter(PlanStep.plan_id == plan.id).order_by(PlanStep.step_index).all() if plan else []
        artifact = db.query(Artifact).filter(Artifact.agent_session_id == session_id).first()

        plan_snapshot = [
            {
                "step_key": s.step_key,
                "step_index": s.step_index,
                "title": s.title,
                "instruction": s.instruction,
                "status": s.status,
                "confidence": s.confidence,
                "locked": s.locked,
                "output_summary": s.output_summary,
            }
            for s in steps
        ]

        artifact_snapshot = {
            "content": artifact.content if artifact else "",
            "version": artifact.current_version if artifact else 1,
        }

        if checkpoint_num is None:
            existing_count = db.query(Checkpoint).filter(Checkpoint.agent_session_id == session_id).count()
            checkpoint_num = existing_count

        cp = Checkpoint(
            agent_session_id=session_id,
            checkpoint_num=checkpoint_num,
            status_snapshot=runtime.status.value if runtime else (s_db.status if s_db else "READY"),
            active_step_id=runtime.active_step_id if runtime else None,
            override_count=runtime.override_count if runtime else (s_db.override_count if s_db else 0),
            require_approval=runtime.require_approval if runtime else False,
            plan_state_json=json.dumps(plan_snapshot),
            artifact_state_json=json.dumps(artifact_snapshot),
        )
        db.add(cp)
        db.commit()
        return checkpoint_num

    def _broadcast_plan(self, session_id: str):
        runtime = self.runtimes.get(session_id)
        if not runtime:
            return

        with SessionLocal() as db:
            s_db = db.query(AgentSession).filter(AgentSession.id == session_id).first()
            plan = db.query(Plan).filter(Plan.agent_session_id == session_id, Plan.is_active == True).first()
            steps = db.query(PlanStep).filter(PlanStep.plan_id == plan.id).order_by(PlanStep.step_index).all() if plan else []
            cp_count = db.query(Checkpoint).filter(Checkpoint.agent_session_id == session_id).count()

            steps_dict = [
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
            ]

        payload = {
            "session_id": session_id,
            "status": runtime.status.value,
            "active_step_id": runtime.active_step_id,
            "autonomy_mode": runtime.autonomy_mode,
            "override_count": runtime.override_count,
            "require_approval": runtime.require_approval,
            "checkpoint_id": max(0, cp_count - 1),
            "checkpoints_count": cp_count,
            "steps": steps_dict,
        }
        runtime.broadcast_sse("plan_update", payload)

    def _log_event(self, db: Session, session_id: str, step_id: Optional[str], event_type: str, payload: dict):
        event = ExecutionEvent(
            agent_session_id=session_id,
            step_id=step_id,
            event_type=event_type,
            payload_json=json.dumps(payload),
            latency_ms=float(payload.get("latency_ms", 0.0)),
        )
        db.add(event)
        db.commit()

    def _log_interaction(self, db: Session, session_id: str, step_id: Optional[str], interaction_type: str, details: dict):
        interaction = HumanInteraction(
            agent_session_id=session_id,
            step_id=step_id,
            interaction_type=interaction_type,
            details_json=json.dumps(details),
        )
        db.add(interaction)
        db.commit()

agent_engine = AgentEngine()
