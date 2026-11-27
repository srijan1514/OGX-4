import uuid
import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_register_and_login_flow():
    unique_email = f"user_{uuid.uuid4().hex[:8]}@vyrox.ai"
    password = "StrongPassword2026!"

    # 1. Register
    reg_resp = client.post("/api/auth/register", json={
        "full_name": "Test Engineer",
        "email": unique_email,
        "password": password,
        "confirm_password": password,
    })
    assert reg_resp.status_code == 201, reg_resp.text
    data = reg_resp.json()
    assert "access_token" in data
    assert data["user"]["email"] == unique_email
    token = data["access_token"]

    # 2. Duplicate registration should fail
    dup_resp = client.post("/api/auth/register", json={
        "full_name": "Duplicate User",
        "email": unique_email,
        "password": password,
        "confirm_password": password,
    })
    assert dup_resp.status_code == 400
    assert "already exists" in dup_resp.text

    # 3. Password mismatch validation
    mismatch_resp = client.post("/api/auth/register", json={
        "full_name": "Mismatch",
        "email": f"mismatch_{uuid.uuid4().hex[:6]}@vyrox.ai",
        "password": password,
        "confirm_password": "WrongPassword123!",
    })
    assert mismatch_resp.status_code == 422

    # 4. Login with valid credentials
    login_resp = client.post("/api/auth/login", json={
        "email": unique_email,
        "password": password,
    })
    assert login_resp.status_code == 200
    assert "access_token" in login_resp.json()

    # 5. Login with invalid password
    bad_login = client.post("/api/auth/login", json={
        "email": unique_email,
        "password": "WrongPassword!",
    })
    assert bad_login.status_code == 401

    # 6. Access protected route /api/auth/me
    me_resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == unique_email
