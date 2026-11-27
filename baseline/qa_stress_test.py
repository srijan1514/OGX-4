import asyncio
import csv
import sys
from pathlib import Path
import httpx

# Ensure repo root is in sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

BASE_URL = "http://127.0.0.1:8000"
TELEMETRY_CSV = REPO_ROOT / "data" / "telemetry.csv"


async def run_stress_test():
    print("=" * 60)
    print("RUNNING BASELINE & BACKEND QA STRESS TEST")
    print(f"Target URL: {BASE_URL}")
    print("=" * 60)

    async with httpx.AsyncClient(base_url=BASE_URL, timeout=15.0) as client:
        # Check health
        try:
            health_resp = await client.get("/health")
            assert health_resp.status_code == 200, f"Health check failed: {health_resp.status_code}"
            print("✔ Backend health check OK (HTTP 200)")
        except Exception as e:
            print(f"❌ Failed to reach backend at {BASE_URL}: {e}")
            sys.exit(1)

        participant_id = "qa_user_stress_01"
        task_id = "T1"

        # 1. Start task
        print("\n[1/5] Testing POST /api/start...")
        start_payload = {
            "participant_id": participant_id,
            "task_id": task_id,
            "prompt": "Build highly scalable microservice architecture with edge cache.",
        }
        resp = await client.post("/api/start", json=start_payload)
        assert resp.status_code == 200, f"Start failed: {resp.text}"
        data = resp.json()
        session_id = data.get("session_id")
        assert session_id, "session_id missing in /api/start response"
        print(f"✔ Task started. Session ID: {session_id}")

        # 2. Rapid interrupt and resume cycles
        print("\n[2/5] Testing rapid interrupt/resume cycles...")
        for i in range(2):
            int_resp = await client.post(f"/api/interrupt/{session_id}")
            assert int_resp.status_code == 200, f"Interrupt #{i+1} failed: {int_resp.text}"
            print(f"  ✔ Cycle #{i+1} Interrupt HTTP 200")

            await asyncio.sleep(0.05)

            res_resp = await client.post(f"/api/resume/{session_id}")
            assert res_resp.status_code == 200, f"Resume #{i+1} failed: {res_resp.text}"
            print(f"  ✔ Cycle #{i+1} Resume HTTP 200")

        # 3. Lock step_1
        print("\n[3/5] Testing POST /api/step/lock...")
        lock_resp = await client.post(
            "/api/step/lock",
            json={"session_id": session_id, "step_id": "step_1", "locked": True},
        )
        assert lock_resp.status_code == 200, f"Lock failed: {lock_resp.text}"
        print("✔ Step step_1 locked successfully (HTTP 200)")

        # 4. Edit step (testing override on step)
        print("\n[4/5] Testing POST /api/step/edit...")
        edit_resp = await client.post(
            "/api/step/edit",
            json={
                "session_id": session_id,
                "step_id": "step_1",
                "title": "Human Override: Critical TLS & Ingress Topology",
                "instruction": "Enforce strict mTLS and PCI-DSS compliance checks",
            },
        )
        assert edit_resp.status_code == 200, f"Edit failed: {edit_resp.text}"
        print("✔ Step edit succeeded (HTTP 200)")

        # 5. Rollback to checkpoint 0
        print("\n[5/5] Testing POST /api/rollback/{session_id}/0...")
        rollback_resp = await client.post(f"/api/rollback/{session_id}/0")
        assert rollback_resp.status_code == 200, f"Rollback failed: {rollback_resp.text}"
        print("✔ Rollback to checkpoint 0 succeeded (HTTP 200)")

    # Verify telemetry CSV persistence
    print("\nVerifying data/telemetry.csv persistence...")
    assert TELEMETRY_CSV.exists(), f"Telemetry file {TELEMETRY_CSV} does not exist!"
    
    with open(TELEMETRY_CSV, mode="r", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))
        qa_rows = [r for r in reader if r.get("participant_id") == participant_id]
        print(f"Found {len(qa_rows)} logged telemetry events for {participant_id}:")
        for row in qa_rows:
            print(f"  -> {row.get('event_type')} (condition={row.get('condition')}, step={row.get('step_id')}, override_count={row.get('override_count')})")
        
        assert len(qa_rows) >= 5, f"Expected at least 5 logged rows for {participant_id}, found {len(qa_rows)}"

    print("\n" + "=" * 60)
    print("ALL QA STRESS TEST ASSERTIONS PASSED WITH ZERO ERRORS!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_stress_test())
