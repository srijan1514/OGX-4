import asyncio
import copy
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field

# Ensure repo root is in sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from baseline.telemetry import log_event
from backend.llm_client import call_llm, CORE_SYSTEM_PROMPT


class PlanStep(BaseModel):
    step_id: str
    title: str
    instruction: str
    status: str = "pending"  # pending, in_progress, completed, failed, paused
    confidence: float = 0.90  # Green>=0.8, Yellow 0.5-0.79, Red<0.5
    locked: bool = False


class ArtifactSection(BaseModel):
    section_id: str
    section_title: str
    content: str = ""
    locked: bool = False


# Standard 5-step task plan templates
TASK_TEMPLATES: Dict[str, List[Dict[str, Any]]] = {
    "T1": [
        {
            "step_id": "step_1",
            "title": "Ingress & Edge Topology",
            "instruction": "Design Envoy/eBPF edge proxies, TLS 1.3 termination, and token-bucket rate limiting.",
            "confidence": 0.94,
        },
        {
            "step_id": "step_2",
            "title": "Stateful Session Protocol",
            "instruction": "Specify SSE wire-protocol streaming, zero-copy buffer pools, and async queues.",
            "confidence": 0.88,
        },
        {
            "step_id": "step_3",
            "title": "Distributed Caching & Invalidation",
            "instruction": "Design Redis cluster sharding, probabilistic cache invalidation (XFetch), and TTL jitter.",
            "confidence": 0.76,  # Yellow confidence
        },
        {
            "step_id": "step_4",
            "title": "Fault Tolerance & Circuit Breaking",
            "instruction": "Define 5% error budget threshold, 10s sliding window circuit breaker, and read-only degraded mode.",
            "confidence": 0.82,
        },
        {
            "step_id": "step_5",
            "title": "Verification & Observability SLA",
            "instruction": "Establish synthetic health probes, OpenTelemetry trace contexts, and P99 latency SLO (<120ms).",
            "confidence": 0.48,  # Red confidence (highlights need for human review)
        },
    ],
    "T2": [
        {
            "step_id": "step_1",
            "title": "Incident Timeline Reconstruction",
            "instruction": "Reconstruct exact timestamp sequence of cache cluster saturation and DB cascade.",
            "confidence": 0.95,
        },
        {
            "step_id": "step_2",
            "title": "Root Cause Identification",
            "instruction": "Analyze hotkey skew on shard 04, connection pool exhaustion, and network saturation.",
            "confidence": 0.89,
        },
        {
            "step_id": "step_3",
            "title": "Immediate Hotfix Rollout",
            "instruction": "Implement dynamic client-side TTL jitter (+-15%) and emergency query rate-limiting.",
            "confidence": 0.65,  # Yellow confidence
        },
        {
            "step_id": "step_4",
            "title": "Systemic Resilience Fixes",
            "instruction": "Enforce strict 100KB payload caps per key and database connection pool circuit shedding.",
            "confidence": 0.84,
        },
        {
            "step_id": "step_5",
            "title": "Action Items & SLA Prevention",
            "instruction": "Define automated chaos testing drills, dashboard alerts, and updated on-call runbooks.",
            "confidence": 0.42,  # Red confidence
        },
    ],
    "T3": [
        {
            "step_id": "step_1",
            "title": "Canary & Phased Ramp Matrix",
            "instruction": "Define 2% European canary slice for 24h, progressive 10%->25%->50%->100% daily rollout.",
            "confidence": 0.92,
        },
        {
            "step_id": "step_2",
            "title": "SLO & Telemetry Gating",
            "instruction": "Set strict gates: P99 latency <= 120ms, error rate < 0.01%, synthetic transaction validation.",
            "confidence": 0.86,
        },
        {
            "step_id": "step_3",
            "title": "Contingency & Auto-Abort Criteria",
            "instruction": "Specify trigger criteria: automated abort if P99 latency > 250ms for >= 3 continuous minutes.",
            "confidence": 0.72,  # Yellow confidence
        },
        {
            "step_id": "step_4",
            "title": "Data Migration & Schema Synchronization",
            "instruction": "Dual-write verification with shadow reads and real-time CDC consistency auditing.",
            "confidence": 0.58,  # Yellow confidence
        },
        {
            "step_id": "step_5",
            "title": "Executive Sign-Off & Communications",
            "instruction": "Prepare internal/external stakeholder status pages, war room schedule, and rollback fallback DNS.",
            "confidence": 0.45,  # Red confidence
        },
    ],
}


class SessionState:
    def __init__(self, session_id: str, participant_id: str, task_id: str, prompt: str):
        self.session_id = session_id
        self.participant_id = participant_id
        self.task_id = task_id
        self.prompt = prompt
        self.status = "initialized"
        
        # 5-step plan initialization
        self.steps: List[PlanStep] = self._create_initial_plan(task_id, prompt)
        
        # Modular artifact dict
        self.artifacts: Dict[str, ArtifactSection] = {
            step.step_id: ArtifactSection(
                section_id=step.step_id,
                section_title=step.title,
                content=f"*Pending generation for step '{step.title}'...*",
                locked=False,
            )
            for step in self.steps
        }
        
        self.active_step_id: Optional[str] = None
        self.override_count: int = 0
        self.require_approval: bool = False
        
        # Async concurrency primitives
        self.pause_event = asyncio.Event()
        self.pause_event.set()  # Initially running
        self.approval_event = asyncio.Event()
        self.approval_event.set()
        
        # SSE broadcasting queue
        self.sse_queue: asyncio.Queue = asyncio.Queue()
        self.worker_task: Optional[asyncio.Task] = None
        
        # Checkpoints for rollback
        self.checkpoints: List[dict] = []
        self._save_checkpoint()  # Checkpoint 0 (initial state)

    def _create_initial_plan(self, task_id: str, prompt: str) -> List[PlanStep]:
        template = TASK_TEMPLATES.get(task_id)
        if template:
            return [PlanStep(**item) for item in template]
        
        # Default fallback 5-step plan
        return [
            PlanStep(step_id="step_1", title="System Architecture & Ingress", instruction=f"Draft topology for: {prompt[:60]}", confidence=0.92),
            PlanStep(step_id="step_2", title="Data Modeling & Persistence", instruction="Specify state representation and data storage schemas.", confidence=0.85),
            PlanStep(step_id="step_3", title="Component Logic & Coordination", instruction="Detail execution workflows and async message buses.", confidence=0.74),
            PlanStep(step_id="step_4", title="Security & Fault Resilience", instruction="Define authentication boundaries and fallback behaviors.", confidence=0.81),
            PlanStep(step_id="step_5", title="Telemetry & Verification Milestones", instruction="Establish telemetry metrics and test verification plan.", confidence=0.46),
        ]

    def _save_checkpoint(self):
        """Deep-copy snapshot of session state per step."""
        snapshot = {
            "checkpoint_id": len(self.checkpoints),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": self.status,
            "active_step_id": self.active_step_id,
            "override_count": self.override_count,
            "require_approval": self.require_approval,
            "steps": [step.model_dump() for step in self.steps],
            "artifacts": {k: v.model_dump() for k, v in self.artifacts.items()},
        }
        self.checkpoints.append(snapshot)
        return snapshot["checkpoint_id"]

    def rollback(self, checkpoint_id: int) -> bool:
        """Rollback state to specified checkpoint index."""
        if checkpoint_id < 0 or checkpoint_id >= len(self.checkpoints):
            return False
        
        cp = self.checkpoints[checkpoint_id]
        self.status = cp["status"]
        self.active_step_id = cp["active_step_id"]
        self.steps = [PlanStep(**s) for s in copy.deepcopy(cp["steps"])]
        self.artifacts = {k: ArtifactSection(**v) for k, v in copy.deepcopy(cp["artifacts"]).items()}
        
        # Rolling back is an override/intervention
        self.record_override(reason=f"Rollback to checkpoint {checkpoint_id}")
        return True

    def record_override(self, reason: str = ""):
        """Increment override count and trigger adaptive autonomy if threshold met."""
        self.override_count += 1
        log_event(
            participant_id=self.participant_id,
            condition="HAI",
            task_id=self.task_id,
            event_type="override_triggered",
            step_id=self.active_step_id or "",
            override_count=self.override_count,
            metadata=f"Override #{self.override_count}: {reason}",
        )

        # Adaptive autonomy rule: when override_count >= 2, set require_approval=True
        if self.override_count >= 2 and not self.require_approval:
            self.require_approval = True
            self.pause_event.clear()  # Pause before next step
            self.approval_event.clear()
            self.emit_autonomy_mode(
                reason="High user intervention frequency detected (>=2 overrides). Autonomy reduced to Human-in-the-loop."
            )

    def get_steps_dict(self) -> List[dict]:
        return [s.model_dump() for s in self.steps]

    def get_artifacts_dict(self) -> Dict[str, dict]:
        return {k: v.model_dump() for k, v in self.artifacts.items()}

    def emit_event(self, event_name: str, payload: dict):
        """Enqueue SSE event formatted strictly as event: <event_name>\ndata: <single_line_json>\n\n"""
        single_line_json = json.dumps(payload, separators=(',', ':'))
        raw_sse = f"event: {event_name}\ndata: {single_line_json}\n\n"
        self.sse_queue.put_nowait(raw_sse)

    def emit_plan_update(self):
        payload = {
            "session_id": self.session_id,
            "steps": self.get_steps_dict(),
            "active_step_id": self.active_step_id,
            "checkpoint_id": max(0, len(self.checkpoints) - 1),
            "override_count": self.override_count,
            "require_approval": self.require_approval,
        }
        self.emit_event("plan_update", payload)

    def emit_artifact_patch(self, step_id: str, section_id: str, title: str, content: str, locked: bool):
        payload = {
            "session_id": self.session_id,
            "step_id": step_id,
            "section_id": section_id,
            "section_title": title,
            "content": content,
            "op": "replace",
            "locked": locked,
            "checkpoint_id": max(0, len(self.checkpoints) - 1),
        }
        self.emit_event("artifact_patch", payload)

    def emit_interrupt_ack(self):
        payload = {
            "session_id": self.session_id,
            "status": "paused",
            "active_step_id": self.active_step_id or "",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self.emit_event("interrupt_ack", payload)

    def emit_autonomy_mode(self, reason: str):
        payload = {
            "session_id": self.session_id,
            "require_approval": self.require_approval,
            "override_count": self.override_count,
            "reason": reason,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self.emit_event("autonomy_mode", payload)

    def emit_done(self):
        payload = {
            "session_id": self.session_id,
            "status": "completed",
            "total_steps": len(self.steps),
            "override_count": self.override_count,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self.emit_event("done", payload)


async def run_agent_loop(state: SessionState):
    """Execution loop stepping through the plan, updating modular artifacts, and handling pauses."""
    try:
        state.status = "running"
        state.emit_plan_update()

        for step in state.steps:
            # Check pause event (user interrupt)
            await state.pause_event.wait()

            # Adaptive autonomy check: if require_approval is set, wait for explicit user approval
            if state.require_approval:
                step.status = "paused"
                state.active_step_id = step.step_id
                state.emit_plan_update()
                state.emit_autonomy_mode(
                    reason=f"Approval required before executing step '{step.title}'."
                )
                await state.approval_event.wait()
                await state.pause_event.wait()

            # Set active step
            step.status = "in_progress"
            state.active_step_id = step.step_id
            state.emit_plan_update()

            # Log step start in telemetry
            log_event(
                participant_id=state.participant_id,
                condition="HAI",
                task_id=state.task_id,
                event_type="step_start",
                step_id=step.step_id,
                override_count=state.override_count,
                metadata=f"Starting step: {step.title}",
            )

            # Generate content for artifact section via LLM client
            t0 = time.perf_counter()
            user_prompt = (
                f"Task ID: {state.task_id}\n"
                f"Overall Task: {state.prompt}\n"
                f"Step ID: {step.step_id}\n"
                f"Step Title: {step.title}\n"
                f"Step Instruction: {step.instruction}\n\n"
                f"Generate a rigorous, technical, markdown-formatted artifact section addressing this step."
            )
            generated_content = await call_llm(CORE_SYSTEM_PROMPT, user_prompt)
            latency_ms = (time.perf_counter() - t0) * 1000.0

            # Log step generation in telemetry
            log_event(
                participant_id=state.participant_id,
                condition="HAI",
                task_id=state.task_id,
                event_type="step_generated",
                step_id=step.step_id,
                override_count=state.override_count,
                latency_ms=latency_ms,
                metadata=f"Generated {len(generated_content)} chars",
            )

            # Update artifact section ONLY if not locked
            section = state.artifacts.get(step.step_id)
            if section and not section.locked:
                section.content = generated_content
                state.emit_artifact_patch(
                    step_id=step.step_id,
                    section_id=section.section_id,
                    title=section.section_title,
                    content=section.content,
                    locked=section.locked,
                )
            elif section and section.locked:
                log_event(
                    participant_id=state.participant_id,
                    condition="HAI",
                    task_id=state.task_id,
                    event_type="locked_section_preserved",
                    step_id=step.step_id,
                    override_count=state.override_count,
                    metadata=f"Preserved user locked section: {section.section_title}",
                )

            # Step completed
            step.status = "completed"
            checkpoint_id = state._save_checkpoint()
            state.emit_plan_update()

            # Small delay between steps for visual feedback
            await asyncio.sleep(0.4)

        # Finished all steps
        state.status = "completed"
        state.active_step_id = None
        state.emit_plan_update()
        state.emit_done()

        log_event(
            participant_id=state.participant_id,
            condition="HAI",
            task_id=state.task_id,
            event_type="task_complete",
            override_count=state.override_count,
            metadata=f"Successfully completed all {len(state.steps)} steps in HAI condition",
        )

    except asyncio.CancelledError:
        state.status = "aborted"
        log_event(
            participant_id=state.participant_id,
            condition="HAI",
            task_id=state.task_id,
            event_type="task_aborted",
            override_count=state.override_count,
            metadata="Agent task was cancelled",
        )
    except Exception as exc:
        state.status = "failed"
        log_event(
            participant_id=state.participant_id,
            condition="HAI",
            task_id=state.task_id,
            event_type="error",
            override_count=state.override_count,
            metadata=f"Agent error: {exc}",
        )
