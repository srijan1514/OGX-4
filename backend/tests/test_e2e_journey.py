import uuid
import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_complete_e2e_journey():
    # 1. Register a new user
    user_email = f"e2e_{uuid.uuid4().hex[:8]}@vyrox.ai"
    user_pass = "VyroxMasterPass2026!"
    reg_resp = client.post("/api/auth/register", json={
        "full_name": "E2E Lead Engineer",
        "email": user_email,
        "password": user_pass,
        "confirm_password": user_pass,
    })
    assert reg_resp.status_code == 201
    token = reg_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create a new task
    task_resp = client.post("/api/tasks", headers=headers, json={
        "title": "E2E Distributed Gateway Spec",
        "description": "Design an eBPF-accelerated proxy cluster with automated circuit breaking",
        "category": "Architecture",
        "complexity": 2.2,
        "autonomy_mode": "balanced",
    })
    assert task_resp.status_code == 201
    task_id = task_resp.json()["id"]

    # 3. Start Agent Session
    start_resp = client.post("/api/agent/start", headers=headers, json={
        "task_id": task_id,
        "prompt": "Design an eBPF-accelerated proxy cluster",
        "autonomy_mode": "balanced",
    })
    assert start_resp.status_code == 200
    start_data = start_resp.json()
    session_id = start_data["session_id"]
    assert len(start_data["steps"]) >= 4

    # 4. Pause execution
    pause_resp = client.post(f"/api/agent/pause/{session_id}", headers=headers)
    assert pause_resp.status_code == 200

    # 5. Lock and edit a step
    lock_resp = client.post("/api/agent/step/lock", headers=headers, json={
        "session_id": session_id,
        "step_id": "step_1",
        "locked": True,
    })
    assert lock_resp.status_code == 200

    edit_resp = client.post("/api/agent/step/edit", headers=headers, json={
        "session_id": session_id,
        "step_id": "step_1",
        "title": "Human Customized Ingress Topology",
        "instruction": "Enforce strict mutual TLS with hardware security modules.",
    })
    assert edit_resp.status_code == 200

    # 6. Edit shared artifact
    art_resp = client.post("/api/agent/artifact/edit", headers=headers, json={
        "session_id": session_id,
        "section_id": "step_1",
        "content": "# E2E Architecture\n\nUser approved security baseline.",
    })
    assert art_resp.status_code == 200

    # 7. Checkpoints inspection & Rollback
    cp_resp = client.get(f"/api/agent/checkpoints/{session_id}", headers=headers)
    assert cp_resp.status_code == 200
    cps = cp_resp.json()
    assert len(cps) >= 1

    rb_resp = client.post(f"/api/agent/rollback/{session_id}/0", headers=headers)
    assert rb_resp.status_code == 200

    # 8. Submit 1-7 ratings
    fb_resp = client.post("/api/evaluation/feedback", headers=headers, json={
        "task_id": task_id,
        "agent_session_id": session_id,
        "effort_score": 2.5,
        "trust_score": 6.8,
        "control_score": 6.9,
        "comments": "End-to-end journey verified with zero issues.",
    })
    assert fb_resp.status_code == 201

    # 9. Verify analytics
    ana_resp = client.get("/api/evaluation/analytics")
    assert ana_resp.status_code == 200
    analytics = ana_resp.json()
    assert analytics["total_tasks"] >= 1
