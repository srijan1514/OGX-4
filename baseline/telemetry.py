import csv
import os
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path

# Fallback: ensure repo root is in sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

DATA_DIR = REPO_ROOT / "data"
TELEMETRY_FILE = DATA_DIR / "telemetry.csv"

HEADER = [
    "participant_id",
    "condition",
    "task_id",
    "timestamp",
    "event_type",
    "step_id",
    "override_count",
    "latency_ms",
    "metadata",
]

_lock = threading.Lock()


def log_event(
    participant_id: str,
    condition: str,
    task_id: str,
    event_type: str,
    step_id: str = "",
    override_count: int = 0,
    latency_ms: float = 0.0,
    metadata: str = "",
) -> dict:
    """Thread-safe CSV logger appending to data/telemetry.csv.
    
    Auto-creates parent directory and header row if missing.
    Matches contracts/telemetry_schema.csv.
    """
    timestamp = datetime.now(timezone.utc).isoformat()
    
    clean_metadata = str(metadata).replace("\r", " ").replace("\n", " ").strip()
    if len(clean_metadata) > 200:
        clean_metadata = clean_metadata[:197] + "..."

    row = {
        "participant_id": str(participant_id).strip(),
        "condition": str(condition).strip(),
        "task_id": str(task_id).strip(),
        "timestamp": timestamp,
        "event_type": str(event_type).strip(),
        "step_id": str(step_id).strip(),
        "override_count": int(override_count),
        "latency_ms": f"{float(latency_ms):.2f}",
        "metadata": clean_metadata,
    }

    with _lock:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        file_exists = TELEMETRY_FILE.exists()
        needs_header = not file_exists or TELEMETRY_FILE.stat().st_size == 0
        
        with open(TELEMETRY_FILE, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=HEADER)
            if needs_header:
                writer.writeheader()
            writer.writerow(row)

    return row


if __name__ == "__main__":
    # Quick self-test
    res = log_event("test_p0", "Baseline", "T1", "self_test", latency_ms=12.5, metadata="Telemetry initialized")
    print(f"Logged event successfully: {res}")
