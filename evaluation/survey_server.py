import csv
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

# Ensure repo root is in sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

app = FastAPI(title="Evaluation Survey Server", version="1.0.0")

# CORS requirement: allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = REPO_ROOT / "data"
SURVEY_CSV = DATA_DIR / "survey_results.csv"
HTML_PATH = Path(__file__).resolve().parent / "survey.html"

_lock = threading.Lock()

SURVEY_HEADERS = [
    "participant_id",
    "condition",
    "task_id",
    "timestamp",
    "mental_demand",
    "physical_demand",
    "temporal_demand",
    "performance",
    "effort",
    "frustration",
    "overall_tlx",
    "trust",
    "control",
    "notes",
]


class SurveySubmission(BaseModel):
    participant_id: str
    condition: str
    task_id: str
    mental_demand: float
    physical_demand: float
    temporal_demand: float
    performance: float
    effort: float
    frustration: float
    trust: float
    control: float
    notes: str = ""


@app.get("/", response_class=HTMLResponse)
async def get_survey():
    if not HTML_PATH.exists():
        raise HTTPException(status_code=404, detail="survey.html not found")
    return HTMLResponse(content=HTML_PATH.read_text(encoding="utf-8"))


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "evaluation", "port": 8002}


@app.post("/api/survey")
async def post_survey(sub: SurveySubmission):
    timestamp = datetime.now(timezone.utc).isoformat()
    # Unweighted NASA-TLX overall workload calculation (mean of 6 dimensions)
    overall_tlx = (
        sub.mental_demand
        + sub.physical_demand
        + sub.temporal_demand
        + sub.performance
        + sub.effort
        + sub.frustration
    ) / 6.0

    clean_notes = sub.notes.replace("\r", " ").replace("\n", " ").strip()

    row = {
        "participant_id": sub.participant_id.strip(),
        "condition": sub.condition.strip(),
        "task_id": sub.task_id.strip(),
        "timestamp": timestamp,
        "mental_demand": f"{sub.mental_demand:.1f}",
        "physical_demand": f"{sub.physical_demand:.1f}",
        "temporal_demand": f"{sub.temporal_demand:.1f}",
        "performance": f"{sub.performance:.1f}",
        "effort": f"{sub.effort:.1f}",
        "frustration": f"{sub.frustration:.1f}",
        "overall_tlx": f"{overall_tlx:.2f}",
        "trust": f"{sub.trust:.1f}",
        "control": f"{sub.control:.1f}",
        "notes": clean_notes,
    }

    with _lock:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        file_exists = SURVEY_CSV.exists()
        needs_header = not file_exists or SURVEY_CSV.stat().st_size == 0
        with open(SURVEY_CSV, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=SURVEY_HEADERS)
            if needs_header:
                writer.writeheader()
            writer.writerow(row)

    return {"status": "recorded", "participant_id": sub.participant_id, "condition": sub.condition}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("evaluation.survey_server:app", host="0.0.0.0", port=8002, reload=False)
