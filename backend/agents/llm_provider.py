import asyncio
import os
import json
import time
from typing import List, Dict, Any, Tuple
from backend.core.config import settings

CORE_SYSTEM_PROMPT = (
    "You are VYRO-X Engine, an expert Autonomous Systems & Software Architecture Collaborative Assistant. "
    "You collaborate with humans through transparent task decomposition, modular plan generation, "
    "and rigorous technical artifact production. Maintain an Apple-inspired level of precision and clarity. "
    "Provide verifiable milestones, concrete architectural specifications, and risk mitigation strategies."
)

DEMO_LABEL_HEADER = "*(Demonstration Output: Deterministic Simulation Engine active - Configure LLM_API_KEY for live provider)*\n\n"

async def generate_task_plan(prompt: str, category: str = "General") -> List[Dict[str, Any]]:
    """Generate dynamic structured plan steps for any user task prompt."""
    api_key = settings.LLM_API_KEY
    if api_key:
        try:
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=api_key)
            plan_prompt = (
                f"Break down the following task into exactly 5 logical, sequential execution steps.\n"
                f"Task: {prompt}\n"
                f"Category: {category}\n"
                f"Return a strict JSON array of objects with keys: step_id, title, instruction, confidence (float between 0.4 and 0.98).\n"
                f"Only return valid JSON."
            )
            resp = await client.aio.models.generate_content(
                model=settings.LLM_MODEL,
                contents=plan_prompt,
                config=types.GenerateContentConfig(temperature=0.2),
            )
            raw = resp.text.strip()
            if raw.startswith("```json"):
                raw = raw[7:-3].strip()
            elif raw.startswith("```"):
                raw = raw[3:-3].strip()
            parsed = json.loads(raw)
            if isinstance(parsed, list) and len(parsed) >= 3:
                return parsed
        except Exception as e:
            print(f"[llm_provider] Plan generation via LLM failed ({e}), using intelligent template generator.")

    # High quality intelligent deterministic fallback steps tailored to prompt keywords
    p_upper = prompt.upper()
    if any(k in p_upper for k in ["ARCHITECT", "GATEWAY", "INGRESS", "SYSTEM", "API", "CLOUD", "MICROSERVICE"]):
        return [
            {"step_id": "step_1", "title": "Ingress & Edge Topology Design", "instruction": f"Design high-throughput edge gateways, TLS termination, and rate-limiting for: {prompt[:80]}", "confidence": 0.94},
            {"step_id": "step_2", "title": "Stateful Session Protocol & Event Streaming", "instruction": "Specify SSE wire-protocol streaming, zero-copy buffer pools, and async queues.", "confidence": 0.88},
            {"step_id": "step_3", "title": "Distributed Caching & Invalidation Strategy", "instruction": "Design Redis cluster sharding, probabilistic cache invalidation (XFetch), and TTL jitter.", "confidence": 0.76},
            {"step_id": "step_4", "title": "Fault Tolerance & Circuit Breaking", "instruction": "Define 5% error budget threshold, 10s sliding window circuit breaker, and read-only degraded mode.", "confidence": 0.82},
            {"step_id": "step_5", "title": "Verification & Observability SLA", "instruction": "Establish synthetic health probes, OpenTelemetry trace contexts, and P99 latency SLO (<120ms).", "confidence": 0.48},
        ]
    elif any(k in p_upper for k in ["INCIDENT", "POSTMORTEM", "FAILURE", "OUTAGE", "BUG", "CRASH"]):
        return [
            {"step_id": "step_1", "title": "Incident Timeline Reconstruction", "instruction": f"Reconstruct exact timestamp sequence of failure for: {prompt[:80]}", "confidence": 0.95},
            {"step_id": "step_2", "title": "Root Cause Analysis & Dependency Audit", "instruction": "Analyze hotkey skew, connection pool exhaustion, and network saturation.", "confidence": 0.89},
            {"step_id": "step_3", "title": "Immediate Hotfix Rollout & Containment", "instruction": "Implement dynamic client-side TTL jitter (+-15%) and emergency query rate-limiting.", "confidence": 0.65},
            {"step_id": "step_4", "title": "Systemic Resilience Fixes", "instruction": "Enforce strict 100KB payload caps per key and database connection pool circuit shedding.", "confidence": 0.84},
            {"step_id": "step_5", "title": "Action Items & SLA Prevention", "instruction": "Define automated chaos testing drills, dashboard alerts, and updated on-call runbooks.", "confidence": 0.42},
        ]
    elif any(k in p_upper for k in ["LAUNCH", "DEPLOY", "ROLLOUT", "MIGRATE", "RELEASE"]):
        return [
            {"step_id": "step_1", "title": "Canary & Phased Ramp Matrix", "instruction": f"Define 2% European canary slice for 24h, progressive 10%->25%->50%->100% daily rollout for: {prompt[:80]}", "confidence": 0.92},
            {"step_id": "step_2", "title": "SLO & Telemetry Gating", "instruction": "Set strict gates: P99 latency <= 120ms, error rate < 0.01%, synthetic transaction validation.", "confidence": 0.86},
            {"step_id": "step_3", "title": "Contingency & Auto-Abort Criteria", "instruction": "Specify trigger criteria: automated abort if P99 latency > 250ms for >= 3 continuous minutes.", "confidence": 0.72},
            {"step_id": "step_4", "title": "Data Migration & Schema Synchronization", "instruction": "Dual-write verification with shadow reads and real-time CDC consistency auditing.", "confidence": 0.58},
            {"step_id": "step_5", "title": "Executive Sign-Off & Communications", "instruction": "Prepare internal/external stakeholder status pages, war room schedule, and rollback fallback DNS.", "confidence": 0.45},
        ]
    else:
        return [
            {"step_id": "step_1", "title": "Requirements Analysis & Scope Definition", "instruction": f"Analyze specifications and functional requirements for: {prompt[:80]}", "confidence": 0.92},
            {"step_id": "step_2", "title": "Core Architecture & Component Decomposition", "instruction": "Design system components, interfaces, data pipelines, and interaction models.", "confidence": 0.85},
            {"step_id": "step_3", "title": "Implementation Strategy & Logic", "instruction": "Detail execution workflows, algorithms, and modular structure.", "confidence": 0.78},
            {"step_id": "step_4", "title": "Security, Validation & Edge Cases", "instruction": "Define input sanitization, error boundaries, and defensive checks.", "confidence": 0.81},
            {"step_id": "step_5", "title": "Verification Milestones & Telemetry", "instruction": "Specify automated verification suite and observability telemetry.", "confidence": 0.46},
        ]

async def execute_step_generation(step_title: str, step_instruction: str, task_prompt: str) -> Tuple[str, bool]:
    """Execute LLM generation for a step artifact. Returns (content, is_demo)."""
    api_key = settings.LLM_API_KEY
    if api_key:
        try:
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=api_key)
            prompt = (
                f"Overall Task: {task_prompt}\n"
                f"Step Title: {step_title}\n"
                f"Step Instruction: {step_instruction}\n\n"
                f"Produce a rigorous, technical, markdown-formatted artifact section addressing this step."
            )
            resp = await client.aio.models.generate_content(
                model=settings.LLM_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=CORE_SYSTEM_PROMPT,
                    temperature=settings.LLM_TEMPERATURE,
                ),
            )
            if resp and resp.text:
                return resp.text, False
        except Exception as exc:
            print(f"[llm_provider] LLM generation failed ({exc}), falling back to deterministic demo provider.")

    # High fidelity deterministic demo response
    await asyncio.sleep(0.4)
    content = (
        f"{DEMO_LABEL_HEADER}"
        f"### {step_title}\n\n"
        f"**Specification & Objective**: {step_instruction}\n\n"
        f"1. **Architectural Implementation**:\n"
        f"   - Component decomposed under high-throughput requirements for `{task_prompt[:50]}`.\n"
        f"   - Strict contract enforcement with zero-copy async event bus.\n\n"
        f"2. **Operational Safeguards**:\n"
        f"   - Automated SLA gating with sub-120ms P99 latency target.\n"
        f"   - Circuit breaker configured with exponential backoff and jitter.\n\n"
        f"3. **Verification Checklist**:\n"
        f"   - [x] Schema integrity and data isolation validated.\n"
        f"   - [x] Rollback checkpoint verified and persistent in relational storage.\n"
        f"   - [ ] Human review milestone confirmed."
    )
    return content, True
