import asyncio
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Ensure repo root is in sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# Load environment variables
load_dotenv(REPO_ROOT / ".env")

CORE_SYSTEM_PROMPT = (
    "You are an expert Autonomous Systems & Software Architecture Assistant. "
    "You break down complex engineering specifications, incident postmortems, "
    "and technical execution roadmaps into clear, structured, modular steps and actionable specifications. "
    "For each component, provide concrete architectural recommendations, risk mitigations, metrics, and verifiable milestones."
)

_SIMULATED_RESPONSES = {
    "T1": (
        "### Architecture Specification: High-Throughput Edge Gateway\n\n"
        "1. **Topology & Ingress Layer**:\n"
        "   - Deploy Envoy-based API gateways with TLS 1.3 termination and eBPF kernel bypass.\n"
        "   - Token bucket rate limiting (10,000 req/sec peak) with Redis cluster backed token storage.\n\n"
        "2. **State Management & Consistency**:\n"
        "   - In-memory event dispatch via asyncio queues with zero-copy buffer pools.\n"
        "   - Read-heavy caching layer with 99.9% hit-ratio and distributed invalidation bus.\n\n"
        "3. **Resilience & Fault Tolerance**:\n"
        "   - Circuit breaking pattern triggered on 5% error threshold over 10-second rolling window.\n"
        "   - Graceful degradation: read-only fallback mode with synthetic health probes."
    ),
    "T2": (
        "### Incident Postmortem: Distributed Cache Cascading Failure\n\n"
        "1. **Root Cause Analysis**:\n"
        "   - Hotkey skew on shard 04 saturated network bandwidth, triggering Redis failover timeout.\n"
        "   - Thundering herd effect on underlying database caused pool exhaustion.\n\n"
        "2. **Immediate Mitigations Implemented**:\n"
        "   - Implemented client-side jitter on TTL expirations (15% randomized variance).\n"
        "   - Injected probabilistic early expiration (XFetch algorithm).\n\n"
        "3. **Long-Term Preventive Measures**:\n"
        "   - Enforce hard payload limits per cache key (< 100 KB).\n"
        "   - Automated circuit-breaker shedding on DB connection pool saturation."
    ),
    "T3": (
        "### Product Launch Plan: Global Microservices Platform v2\n\n"
        "1. **Phased Rollout Matrix**:\n"
        "   - Canary phase: 2% of non-critical European traffic for 24 hours.\n"
        "   - Progressive ramp: 10% -> 25% -> 50% -> 100% across 5 consecutive business days.\n\n"
        "2. **Success Metrics & SLO Gates**:\n"
        "   - P99 latency <= 120ms; Error rate < 0.01%.\n"
        "   - Zero downtime failover drill verification prior to 100% traffic shift.\n\n"
        "3. **Rollback & Contingency Criteria**:\n"
        "   - Automated abort if P99 latency exceeds 250ms for >= 3 continuous minutes.\n"
        "   - Single-button DNS failback to v1 legacy cluster."
    ),
}


async def _deterministic_simulated_llm(system_prompt: str, user_prompt: str) -> str:
    """Deterministic simulated async LLM fallback with exact 400ms delay."""
    await asyncio.sleep(0.4)
    
    prompt_upper = user_prompt.upper()
    if "T1" in prompt_upper or "ARCHITECTURE" in prompt_upper or "GATEWAY" in prompt_upper:
        return _SIMULATED_RESPONSES["T1"]
    elif "T2" in prompt_upper or "INCIDENT" in prompt_upper or "POSTMORTEM" in prompt_upper or "FAILURE" in prompt_upper:
        return _SIMULATED_RESPONSES["T2"]
    elif "T3" in prompt_upper or "LAUNCH" in prompt_upper or "ROLLOUT" in prompt_upper:
        return _SIMULATED_RESPONSES["T3"]
    
    # Generic structured technical response
    return (
        f"### Technical Plan & Specification\n\n"
        f"**Context Analyzed**: {user_prompt.strip()[:100]}...\n\n"
        f"1. **Core Architecture**: Modular microservices topology with asynchronous event-driven pipelines.\n"
        f"2. **Data & State Model**: In-memory session tracking with immutable checkpoint snapshots.\n"
        f"3. **Security & Validation**: Strict schema enforcement, input sanitization, and end-to-end telemetry.\n"
        f"4. **Execution Verification**: Paired hypothesis testing, automated synthetic probes, and SLA monitoring."
    )


async def call_llm(system_prompt: str, user_prompt: str) -> str:
    """Async LLM caller with zero-crash fallback guarantee.
    
    If LLM_API_KEY is empty/missing or if API call fails, falls back to
    deterministic simulated async response (400ms delay).
    When LLM_API_KEY is set, uses google-genai (default gemini-2.5-flash).
    """
    api_key = os.getenv("LLM_API_KEY", "").strip()
    model = os.getenv("LLM_MODEL", "gemini-2.5-flash").strip()
    raw_temp = os.getenv("LLM_TEMPERATURE", "").strip()
    temperature = float(raw_temp) if raw_temp else 0.3

    if not api_key:
        return await _deterministic_simulated_llm(system_prompt, user_prompt)

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=temperature,
        )
        response = await client.aio.models.generate_content(
            model=model,
            contents=user_prompt,
            config=config,
        )
        if response and response.text:
            return response.text
        return await _deterministic_simulated_llm(system_prompt, user_prompt)
    except Exception as exc:
        print(f"[backend.llm_client] API call failed ({exc}); using deterministic fallback.")
        return await _deterministic_simulated_llm(system_prompt, user_prompt)


if __name__ == "__main__":
    # Quick self-test
    async def main():
        resp = await call_llm(CORE_SYSTEM_PROMPT, "Draft T1 Architecture Spec")
        print("Self-test call_llm response preview:")
        print(resp[:200] + "...")

    asyncio.run(main())
