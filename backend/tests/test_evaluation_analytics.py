import uuid
import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_evaluation_feedback_and_analytics():
    # Submit user feedback
    fb_resp = client.post("/api/evaluation/feedback", json={
        "task_id": "T1",
        "agent_session_id": f"sess_{uuid.uuid4().hex[:8]}",
        "effort_score": 3.0,
        "trust_score": 6.5,
        "control_score": 6.0,
        "comments": "Great collaboration, seamless rollback.",
    })
    assert fb_resp.status_code == 201, fb_resp.text
    data = fb_resp.json()
    assert data["effort_score"] == 3.0
    assert data["trust_score"] == 6.5
    assert data["control_score"] == 6.0

    # Query analytics summary
    ana_resp = client.get("/api/evaluation/analytics")
    assert ana_resp.status_code == 200
    analytics = ana_resp.json()
    assert "task_completion_rate" in analytics
    assert "avg_effort_score" in analytics
    assert "avg_trust_score" in analytics
    assert "avg_control_score" in analytics
    assert analytics["total_tasks"] >= 1
