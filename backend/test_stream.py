import asyncio
import json
import sys
from pathlib import Path
import httpx

# Ensure repo root is in sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.main import app


async def run_stream_test(base_url: str = None):
    print("=" * 60)
    print("TESTING BACKEND AGENT, SSE STREAM & ADAPTIVE AUTONOMY")
    print("=" * 60)

    # Use ASGI transport for zero-port-conflict direct testing, or target live URL
    if base_url:
        client_kwargs = {"base_url": base_url, "timeout": 20.0}
    else:
        transport = httpx.ASGITransport(app=app)
        client_kwargs = {"transport": transport, "base_url": "http://testserver", "timeout": 20.0}

    async with httpx.AsyncClient(**client_kwargs) as client:
        # 1. Start session
        print("\n[1/6] POST /api/start...")
        start_payload = {
            "participant_id": "test_stream_user",
            "task_id": "T1",
            "prompt": "Test stateful streaming and adaptive autonomy",
        }
        resp = await client.post("/api/start", json=start_payload)
        assert resp.status_code == 200, f"Start failed: {resp.text}"
        data = resp.json()
        session_id = data["session_id"]
        print(f"✔ Started session: {session_id} with {len(data['steps'])} steps.")

        # 2. Test SSE Stream reception
        print("\n[2/6] Connecting to GET /api/stream/{session_id}...")
        events_received = []

        async def stream_consumer():
            async with client.stream("GET", f"/api/stream/{session_id}") as stream_resp:
                assert stream_resp.status_code == 200
                print("✔ SSE stream opened successfully.")
                current_event = None
                async for line in stream_resp.aiter_lines():
                    if line.startswith("event:"):
                        current_event = line.replace("event:", "").strip()
                    elif line.startswith("data:"):
                        data_str = line.replace("data:", "").strip()
                        try:
                            parsed = json.loads(data_str)
                            events_received.append((current_event, parsed))
                        except Exception:
                            pass
                        current_event = None
                    if len(events_received) >= 8:
                        break

        consumer_task = asyncio.create_task(stream_consumer())
        await asyncio.sleep(0.3)

        # 3. Interrupt session
        print("\n[3/6] Testing POST /api/interrupt/{session_id}...")
        int_resp = await client.post(f"/api/interrupt/{session_id}")
        assert int_resp.status_code == 200, f"Interrupt failed: {int_resp.text}"
        print("✔ Interrupt acknowledged (HTTP 200).")

        # 4. First edit (override_count = 1)
        print("\n[4/6] Testing first step edit (override_count -> 1)...")
        edit_1 = await client.post(
            "/api/step/edit",
            json={
                "session_id": session_id,
                "step_id": "step_1",
                "title": "Edited Step 1 (First Human Override)",
            },
        )
        assert edit_1.status_code == 200
        d1 = edit_1.json()
        assert d1["override_count"] == 1, f"Expected override_count 1, got {d1['override_count']}"
        assert d1["require_approval"] is False, "require_approval should still be False after 1 override"
        print(f"✔ First edit applied. Override count: {d1['override_count']}, require_approval: {d1['require_approval']}")

        # 5. Second edit (override_count = 2 -> Adaptive autonomy trigger!)
        print("\n[5/6] Testing second step edit (override_count -> 2, trigger adaptive autonomy)...")
        edit_2 = await client.post(
            "/api/step/edit",
            json={
                "session_id": session_id,
                "step_id": "step_2",
                "title": "Edited Step 2 (Second Human Override)",
            },
        )
        assert edit_2.status_code == 200
        d2 = edit_2.json()
        assert d2["override_count"] == 2, f"Expected override_count 2, got {d2['override_count']}"
        assert d2["require_approval"] is True, "require_approval MUST be True after 2 overrides!"
        print(f"✔ Second edit applied. Override count: {d2['override_count']}, require_approval: {d2['require_approval']}")
        print("✔ ADAPTIVE AUTONOMY SUCCESSFULLY TRIGGERED!")

        # 6. Test Step Expand
        print("\n[6/7] Testing POST /api/step/expand...")
        exp_resp = await client.post(
            "/api/step/expand",
            json={"session_id": session_id, "step_id": "step_1"},
        )
        assert exp_resp.status_code == 200, f"Expand failed: {exp_resp.text}"
        exp_data = exp_resp.json()
        assert exp_data["total_steps"] == 7, f"Expected 7 steps, got {exp_data['total_steps']}"
        print(f"✔ Step expand succeeded. Total steps: {exp_data['total_steps']}")

        # 7. Test Rollback to checkpoint 0
        print("\n[7/7] Testing POST /api/rollback/{session_id}/0...")
        rb_resp = await client.post(f"/api/rollback/{session_id}/0")
        assert rb_resp.status_code == 200, f"Rollback failed: {rb_resp.text}"
        rb_data = rb_resp.json()
        assert rb_data["checkpoint_id"] == 0
        print(f"✔ Rollback to checkpoint 0 succeeded. Override count now: {rb_data['override_count']}")

        # Resume to clean up
        await client.post(f"/api/resume/{session_id}")
        await asyncio.sleep(0.4)
        consumer_task.cancel()
        try:
            await consumer_task
        except asyncio.CancelledError:
            pass

    print("\n" + "=" * 60)
    print("BACKEND STREAM & AGENT TESTS PASSED WITH ZERO ERRORS!")
    print("=" * 60)


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else None
    asyncio.run(run_stream_test(url))
