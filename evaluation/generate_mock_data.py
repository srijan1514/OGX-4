import csv
import random
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

# Ensure repo root is in sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

DATA_DIR = REPO_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

MOCK_TELEMETRY_CSV = DATA_DIR / "mock_telemetry.csv"
MOCK_SURVEY_CSV = DATA_DIR / "mock_survey_results.csv"

TELEMETRY_HEADER = [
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

SURVEY_HEADER = [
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


def generate_mock_datasets():
    random.seed(42)  # Deterministic generation
    base_time = datetime(2026, 11, 20, 10, 0, 0, tzinfo=timezone.utc)

    telemetry_rows = []
    survey_rows = []

    participants = [f"P{i:02d}" for i in range(1, 13)]
    task_pool = ["T1", "T2", "T3"]

    for idx, pid in enumerate(participants):
        p_time = base_time + timedelta(hours=idx * 2)

        # Crossover pair: each participant completes both conditions
        # Half start with HAI, half start with Baseline
        conditions = ["HAI", "Baseline"] if idx % 2 == 0 else ["Baseline", "HAI"]
        t1 = task_pool[idx % 3]
        t2 = task_pool[(idx + 1) % 3]

        for cond_idx, condition in enumerate(conditions):
            task_id = t1 if cond_idx == 0 else t2
            cond_time = p_time + timedelta(minutes=cond_idx * 45)

            if condition == "HAI":
                # HAI Condition: Stateful Agent Workspace
                # Faster completion, lower frustration, high trust & control, explicit overrides
                total_duration_sec = random.uniform(140.0, 220.0)
                overrides = random.choice([1, 2, 2, 3, 4])

                # Telemetry events
                telemetry_rows.append({
                    "participant_id": pid,
                    "condition": "HAI",
                    "task_id": task_id,
                    "timestamp": cond_time.isoformat(),
                    "event_type": "task_start",
                    "step_id": "",
                    "override_count": 0,
                    "latency_ms": "0.00",
                    "metadata": f"Task {task_id} started in HAI condition",
                })

                for step_num in range(1, 6):
                    step_id = f"step_{step_num}"
                    step_time = cond_time + timedelta(seconds=step_num * 25)
                    telemetry_rows.append({
                        "participant_id": pid,
                        "condition": "HAI",
                        "task_id": task_id,
                        "timestamp": step_time.isoformat(),
                        "event_type": "step_start",
                        "step_id": step_id,
                        "override_count": min(overrides, step_num // 2),
                        "latency_ms": "0.00",
                        "metadata": f"Step {step_id} initiated",
                    })

                    gen_lat = random.uniform(380.0, 420.0)
                    telemetry_rows.append({
                        "participant_id": pid,
                        "condition": "HAI",
                        "task_id": task_id,
                        "timestamp": (step_time + timedelta(milliseconds=int(gen_lat))).isoformat(),
                        "event_type": "step_generated",
                        "step_id": step_id,
                        "override_count": min(overrides, step_num // 2),
                        "latency_ms": f"{gen_lat:.2f}",
                        "metadata": "Modular artifact patch generated",
                    })

                # Overrides
                if overrides >= 2:
                    telemetry_rows.append({
                        "participant_id": pid,
                        "condition": "HAI",
                        "task_id": task_id,
                        "timestamp": (cond_time + timedelta(seconds=70)).isoformat(),
                        "event_type": "override_triggered",
                        "step_id": "step_2",
                        "override_count": 2,
                        "latency_ms": "0.00",
                        "metadata": "User edited step parameters",
                    })
                    telemetry_rows.append({
                        "participant_id": pid,
                        "condition": "HAI",
                        "task_id": task_id,
                        "timestamp": (cond_time + timedelta(seconds=75)).isoformat(),
                        "event_type": "autonomy_mode",
                        "step_id": "step_2",
                        "override_count": 2,
                        "latency_ms": "0.00",
                        "metadata": "Adaptive autonomy triggered",
                    })

                telemetry_rows.append({
                    "participant_id": pid,
                    "condition": "HAI",
                    "task_id": task_id,
                    "timestamp": (cond_time + timedelta(seconds=total_duration_sec)).isoformat(),
                    "event_type": "task_complete",
                    "step_id": "",
                    "override_count": overrides,
                    "latency_ms": f"{total_duration_sec * 1000.0:.2f}",
                    "metadata": f"Task completed in {total_duration_sec:.1f}s",
                })

                # Survey responses for HAI
                mental = random.randint(6, 11)
                physical = random.randint(3, 7)
                temporal = random.randint(5, 10)
                perf = random.randint(14, 19)
                effort = random.randint(6, 11)
                frust = random.randint(3, 8)
                overall = (mental + physical + temporal + perf + effort + frust) / 6.0
                trust = round(random.uniform(5.2, 6.8), 1)
                control = round(random.uniform(5.5, 6.9), 1)

                survey_rows.append({
                    "participant_id": pid,
                    "condition": "HAI",
                    "task_id": task_id,
                    "timestamp": (cond_time + timedelta(seconds=total_duration_sec + 30)).isoformat(),
                    "mental_demand": f"{mental:.1f}",
                    "physical_demand": f"{physical:.1f}",
                    "temporal_demand": f"{temporal:.1f}",
                    "performance": f"{perf:.1f}",
                    "effort": f"{effort:.1f}",
                    "frustration": f"{frust:.1f}",
                    "overall_tlx": f"{overall:.2f}",
                    "trust": f"{trust:.1f}",
                    "control": f"{control:.1f}",
                    "notes": "Stateful plan visibility gave great confidence. Rollback and lock made mid-task changes easy.",
                })

            else:
                # Baseline Condition: Prompt-and-Wait Chat
                # Longer duration, higher workload & frustration, lower trust & control
                total_duration_sec = random.uniform(280.0, 410.0)

                telemetry_rows.append({
                    "participant_id": pid,
                    "condition": "Baseline",
                    "task_id": task_id,
                    "timestamp": cond_time.isoformat(),
                    "event_type": "task_start",
                    "step_id": "",
                    "override_count": 0,
                    "latency_ms": "0.00",
                    "metadata": f"Task {task_id} started in Baseline condition",
                })

                for turn in range(1, 4):
                    turn_time = cond_time + timedelta(seconds=turn * 80)
                    telemetry_rows.append({
                        "participant_id": pid,
                        "condition": "Baseline",
                        "task_id": task_id,
                        "timestamp": turn_time.isoformat(),
                        "event_type": "prompt_sent",
                        "step_id": "",
                        "override_count": 0,
                        "latency_ms": "0.00",
                        "metadata": f"Turn {turn} user prompt",
                    })

                    chat_lat = random.uniform(390.0, 440.0)
                    telemetry_rows.append({
                        "participant_id": pid,
                        "condition": "Baseline",
                        "task_id": task_id,
                        "timestamp": (turn_time + timedelta(milliseconds=int(chat_lat))).isoformat(),
                        "event_type": "response_received",
                        "step_id": "",
                        "override_count": 0,
                        "latency_ms": f"{chat_lat:.2f}",
                        "metadata": f"Turn {turn} response received",
                    })

                telemetry_rows.append({
                    "participant_id": pid,
                    "condition": "Baseline",
                    "task_id": task_id,
                    "timestamp": (cond_time + timedelta(seconds=total_duration_sec)).isoformat(),
                    "event_type": "task_complete",
                    "step_id": "",
                    "override_count": 0,
                    "latency_ms": f"{total_duration_sec * 1000.0:.2f}",
                    "metadata": f"Baseline task completed in {total_duration_sec:.1f}s",
                })

                # Survey responses for Baseline
                mental = random.randint(12, 17)
                physical = random.randint(5, 9)
                temporal = random.randint(12, 17)
                perf = random.randint(9, 13)
                effort = random.randint(12, 17)
                frust = random.randint(11, 17)
                overall = (mental + physical + temporal + perf + effort + frust) / 6.0
                trust = round(random.uniform(3.2, 4.5), 1)
                control = round(random.uniform(2.6, 4.0), 1)

                survey_rows.append({
                    "participant_id": pid,
                    "condition": "Baseline",
                    "task_id": task_id,
                    "timestamp": (cond_time + timedelta(seconds=total_duration_sec + 30)).isoformat(),
                    "mental_demand": f"{mental:.1f}",
                    "physical_demand": f"{physical:.1f}",
                    "temporal_demand": f"{temporal:.1f}",
                    "performance": f"{perf:.1f}",
                    "effort": f"{effort:.1f}",
                    "frustration": f"{frust:.1f}",
                    "overall_tlx": f"{overall:.2f}",
                    "trust": f"{trust:.1f}",
                    "control": f"{control:.1f}",
                    "notes": "Had to wait blindly for long outputs. Hard to fix mistakes without re-prompting everything.",
                })

    # Write mock telemetry CSV
    with open(MOCK_TELEMETRY_CSV, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=TELEMETRY_HEADER)
        writer.writeheader()
        writer.writerows(telemetry_rows)

    # Write mock survey CSV
    with open(MOCK_SURVEY_CSV, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=SURVEY_HEADER)
        writer.writeheader()
        writer.writerows(survey_rows)

    print(f"Generated {len(telemetry_rows)} mock telemetry events -> {MOCK_TELEMETRY_CSV}")
    print(f"Generated {len(survey_rows)} mock survey submissions (12 paired participants) -> {MOCK_SURVEY_CSV}")


if __name__ == "__main__":
    generate_mock_datasets()
