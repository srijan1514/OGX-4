# VYRO-X — Collaborative Human-Agent Workspace

> **Official Tagline**: Human Intelligence. Agent Evolution.  
> **Hero Heading**: Work with AI. Stay in Control.

**VYRO-X** is an enterprise-grade intelligent human-agent collaborative workspace that transforms traditional prompt-and-response AI interactions into an interactive, transparent, adaptive, and human-controlled execution environment.

The platform empowers users to collaborate with autonomous AI agents through **live task planning**, **dynamic plan editing**, **shared artifact creation**, **real-time SSE monitoring**, **explicit human approvals**, **cooperative interruption**, **state resumption**, **immutable checkpoints**, **instant rollback**, and **adaptive autonomy calibration**.

---

## 1. System Architecture

```
+-----------------------------------------------------------------------------------------+
|                                    VYRO-X Platform                                      |
+-----------------------------------------------------------------------------------------+
| frontend/ (Port 5173)     | Apple-Inspired Responsive React 18 + Tailwind App           |
|                           |  - Landing Page: Hero, Feature Overview, Interactive Preview|
|                           |  - Authentication: JWT Login & Registration, Isolated State |
|                           |  - Main Dashboard: Tasks List, Summary Cards, Quick Launch  |
|                           |  - Split-Pane Workspace (Primary Product):                  |
|                           |     * Left Pane: Live Agent Plan, Lock, Edit, Expand, Reorder|
|                           |     * Right Pane: Shared Living Artifact, Version Control   |
|                           |     * Execution Bar: Start, Pause, Interrupt, Resume, Rollback|
|                           |  - Analytics & ML Hub: Empirical Metrics & Autonomy Predictor|
|                           |                                                             |
| backend/ (Port 8000)      | Enterprise Stateful Agent Engine (FastAPI + SQLAlchemy 2.x) |
|                           |  - Relational Database Persistence (PostgreSQL & SQLite)     |
|                           |  - Alembic Schema Migrations                                |
|                           |  - PBKDF2 Password Hashing & JWT Authentication             |
|                           |  - Cooperative Interruption & Resumption Engine             |
|                           |  - Real-Time Server-Sent Events (SSE) Wire Protocol         |
|                           |  - Deterministic Zero-Crash Fallback + Gemini LLM Provider  |
|                           |                                                             |
| ml/ (Integrated)          | Adaptive Autonomy Machine Learning Pipeline                 |
|                           |  - Logistic Regression Baseline, Random Forest, Grad Boost  |
|                           |  - Metric Evaluation: Accuracy, Precision, Recall, F1, Latency|
|                           |  - Model Registry & Inference API with Safety Policy Bounds |
|                           |                                                             |
| baseline/ (Port 8001)     | Prompt-and-Wait Conventional Chat Control Service           |
| evaluation/ (Port 8002)   | NASA-TLX & 1-7 Effort, Trust, Control Survey Server         |
+-----------------------------------------------------------------------------------------+
```

---

## 2. Quickstart & Local Setup

### Prerequisites
- Python 3.10+ (tested on Python 3.11)
- Node.js 18+ (tested on Node v26.13)
- npm or pnpm

### 1. Environment Configuration
```bash
cp .env.example .env
# Edit .env with your LLM_API_KEY if desired.
# If left empty, system operates in deterministic demo mode with zero errors.
```

### 2. Database Migrations
Database tables and seed records are automatically initialized on startup. To execute Alembic migrations explicitly:
```bash
cd backend
alembic upgrade head
cd ..
```

### 3. Run Everything Concurrently
Run all 4 unified platform services concurrently with a single command:
```bash
python run_servers.py
```

Or on Windows:
```cmd
start_all.bat
```

### Service Port Allocation
- **VYRO-X Collaborative Workspace**: `http://localhost:5173`
- **VYRO-X Backend API & Swagger Docs**: `http://localhost:8000/docs`
- **Baseline Prompt-and-Wait Control**: `http://localhost:8001`
- **Evaluation Survey Server**: `http://localhost:8002`

---

## 3. Testing & Verification Suites

### 1. Master Self-Verification Suite (All 5 Checks)
```bash
python verify_all.py
```

### 2. Pytest Test Suite
```bash
pytest -v backend/tests
```
Covers authentication, state transitions, step locks, checkpoints, rollback, ML training, ML inference, and full end-to-end user journeys.

### 3. Backend Agent SSE & Adaptive Autonomy Test
```bash
python backend/test_stream.py
```

### 4. Frontend Production Build
```bash
cd frontend
npm run build
```

---

## 4. Key Execution Controls

- **START**: Decomposes task into structured, confidence-scored steps and begins streaming execution.
- **PAUSE**: Temporarily pauses agent execution while preserving current step progress.
- **INTERRUPT**: Cooperative, safe halt that guarantees zero state corruption or lost outputs.
- **RESUME**: Continues execution from the current step instead of restarting.
- **APPROVE**: Human sign-off on sensitive, paused, or low-confidence steps.
- **REJECT**: User rejection marking step for inline editing or human replanning.
- **LOCK STEP**: Prevents the agent from modifying or overwriting user-specified instructions.
- **EXPAND STEP**: Decomposes any step into two granular execution sub-steps.
- **ROLLBACK**: Reverts the entire plan and artifact state to any historical checkpoint snapshot.

---

## 5. Machine Learning Pipeline & Autonomy Calibration

The adaptive autonomy engine calibrates human oversight across three tiers:
1. **Supervised Mode**: High-frequency human approval gating before each step.
2. **Balanced Mode**: Autonomous execution of routine steps; approvals required on low-confidence or user overrides.
3. **Higher Autonomy Mode**: Fully autonomous progression; user can interrupt or change modes immediately.

### Safety Guarantee
The ML recommendation system applies strict safety limits: autonomy is never automatically elevated to High if prior overrides or failures were detected on the task.

---

## 6. License & Branding
VYRO-X is an enterprise AI collaborative workspace platform.  
Copyright © 2026 VYRO-X. All rights reserved.
