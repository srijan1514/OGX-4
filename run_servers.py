import os
import signal
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
os.environ["PYTHONPATH"] = f"{REPO_ROOT};{os.environ.get('PYTHONPATH', '')}"

# Add fnm node to PATH if present
appdata = os.environ.get("APPDATA", "")
if appdata:
    possible_paths = [
        Path(appdata) / "fnm" / "node-versions" / "v26.13.0" / "installation",
        Path(appdata) / "fnm" / "current",
        Path(appdata) / "fnm" / "aliases" / "default",
    ]
    for p in possible_paths:
        if p.exists():
            os.environ["PATH"] = f"{p};{os.environ.get('PATH', '')}"
            break

npm_bin = "npm.cmd" if sys.platform == "win32" else "npm"

def main():
    print("=" * 70)
    print("STARTING VYRO-X PLATFORM (CONCURRENT SUPERVISOR)")
    print("Human Intelligence. Agent Evolution. • Work with AI. Stay in Control.")
    print("=" * 70)

    processes = []
    try:
        print("[1/4] Starting VYRO-X Stateful Agent Backend (port 8000)...")
        p_backend = subprocess.Popen(
            [sys.executable, "-m", "backend.main"],
            cwd=str(REPO_ROOT),
        )
        processes.append(("VYRO-X Backend (:8000)", p_backend))

        print("[2/4] Starting Baseline Prompt-and-Wait Chat (port 8001)...")
        p_baseline = subprocess.Popen(
            [sys.executable, "-m", "baseline.app"],
            cwd=str(REPO_ROOT),
        )
        processes.append(("Baseline Chat (:8001)", p_baseline))

        print("[3/4] Starting Evaluation Survey Server (port 8002)...")
        p_eval = subprocess.Popen(
            [sys.executable, "-m", "evaluation.survey_server"],
            cwd=str(REPO_ROOT),
        )
        processes.append(("Evaluation Survey (:8002)", p_eval))

        print("[4/4] Starting VYRO-X React Collaborative Frontend (port 5173)...")
        p_frontend = subprocess.Popen(
            [npm_bin, "run", "dev"],
            cwd=str(REPO_ROOT / "frontend"),
            shell=(sys.platform == "win32"),
        )
        processes.append(("VYRO-X Frontend (:5173)", p_frontend))

        print("\n" + "=" * 70)
        print("ALL 4 VYRO-X SERVICES SUCCESSFULLY LAUNCHED AND RUNNING:")
        print("  - VYRO-X Collaborative Workspace: http://localhost:5173")
        print("  - VYRO-X Backend API & Docs:      http://localhost:8000/docs")
        print("  - Baseline Prompt-and-Wait Chat:  http://localhost:8001")
        print("  - Evaluation Survey Server:       http://localhost:8002")
        print("=" * 70)
        print("Press Ctrl+C at any time to cleanly stop all services.\n")

        # Monitor processes
        while True:
            time.sleep(1)
            for name, p in processes:
                ret = p.poll()
                if ret is not None:
                    print(f"Warning: {name} exited with code {ret}")

    except KeyboardInterrupt:
        print("\nReceived stop signal. Shutting down all services cleanly...")
    finally:
        for name, p in processes:
            try:
                p.terminate()
                p.wait(timeout=2)
            except Exception:
                try:
                    p.kill()
                except Exception:
                    pass
        print("✔ All services stopped cleanly.")

if __name__ == "__main__":
    main()
