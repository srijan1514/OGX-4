import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.agents.state_machine import AgentExecutionState, validate_state_transition
from fastapi import HTTPException

client = TestClient(app)

def test_state_machine_valid_transitions():
    # Valid
    assert validate_state_transition(AgentExecutionState.CREATED.value, AgentExecutionState.PLANNING.value)
    assert validate_state_transition(AgentExecutionState.PLANNING.value, AgentExecutionState.READY.value)
    assert validate_state_transition(AgentExecutionState.RUNNING.value, AgentExecutionState.PAUSED.value)
    assert validate_state_transition(AgentExecutionState.RUNNING.value, AgentExecutionState.AWAITING_APPROVAL.value)
    assert validate_state_transition(AgentExecutionState.PAUSED.value, AgentExecutionState.RUNNING.value)
    assert validate_state_transition(AgentExecutionState.ROLLING_BACK.value, AgentExecutionState.READY.value)

    # Invalid transitions should raise HTTPException
    with pytest.raises(HTTPException):
        validate_state_transition(AgentExecutionState.CREATED.value, AgentExecutionState.COMPLETED.value)

def test_step_lock_and_override_counting():
    # Start session
    start_resp = client.post("/api/start", json={
        "participant_id": "test_agent_user",
        "task_id": "T1",
        "prompt": "Test state machine",
    })
    assert start_resp.status_code == 200
    sess_id = start_resp.json()["session_id"]

    # Pause execution
    int_resp = client.post(f"/api/interrupt/{sess_id}")
    assert int_resp.status_code == 200

    # Lock step 1
    lock_resp = client.post("/api/step/lock", json={
        "session_id": sess_id,
        "step_id": "step_1",
        "locked": True,
    })
    assert lock_resp.status_code == 200
    assert lock_resp.json()["locked"] is True

    # Edit step
    edit_resp = client.post("/api/step/edit", json={
        "session_id": sess_id,
        "step_id": "step_1",
        "title": "Custom Human Modified Title",
    })
    assert edit_resp.status_code == 200
    assert edit_resp.json()["override_count"] == 1

    # Expand step
    exp_resp = client.post("/api/step/expand", json={
        "session_id": sess_id,
        "step_id": "step_1",
    })
    assert exp_resp.status_code == 200
    assert exp_resp.json()["total_steps"] == 7

    # Checkpoint rollback to 0
    rb_resp = client.post(f"/api/rollback/{sess_id}/0")
    assert rb_resp.status_code == 200
    assert rb_resp.json()["checkpoint_id"] == 0
