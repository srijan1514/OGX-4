import os
import subprocess
import sys
import time
from pathlib import Path
import httpx

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# Ensure fnm node in PATH if present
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

def main():
    print("=" * 70)
    print("STARTING VYRO-X MASTER VERIFICATION & TEST SUITE")
    print("Human Intelligence. Agent Evolution. • Work with AI. Stay in Control.")
    print("=" * 70)

    # 1. Start backend server
    print("\n[1/5] Spawning VYRO-X Backend Server on http://127.0.0.1:8000...")
    proc = subprocess.Popen([sys.executable, "-m", "backend.main"], cwd=str(REPO_ROOT))

    try:
        ready = False
        for _ in range(40):
            try:
                r = httpx.get("http://127.0.0.1:8000/health", timeout=1.0)
                if r.status_code == 200:
                    ready = True
                    break
            except Exception:
                time.sleep(0.25)

        if not ready:
            print("❌ Backend server failed to start or respond within timeout!")
            sys.exit(1)
        print("✔ VYRO-X Backend server is healthy and responding.")

        # 2. Run backend/test_stream.py
        print("\n[2/5] Executing backend/test_stream.py (SSE Stream & Adaptive Autonomy)...")
        ret1 = subprocess.run([sys.executable, "backend/test_stream.py", "http://127.0.0.1:8000"], cwd=str(REPO_ROOT))
        assert ret1.returncode == 0, f"backend/test_stream.py exited with code {ret1.returncode}"
        print("✔ backend/test_stream.py passed (code 0).")

        # 3. Run Pytest suite
        print("\n[3/5] Executing Pytest suite across backend/tests...")
        ret2 = subprocess.run([sys.executable, "-m", "pytest", "-v", "backend/tests"], cwd=str(REPO_ROOT))
        assert ret2.returncode == 0, f"pytest exited with code {ret2.returncode}"
        print("✔ Pytest suite passed with 100% pass rate (code 0).")

        # 4. Run Baseline QA & Telemetry stress test
        print("\n[4/5] Executing baseline/qa_stress_test.py...")
        ret3 = subprocess.run([sys.executable, "baseline/qa_stress_test.py"], cwd=str(REPO_ROOT))
        assert ret3.returncode == 0, f"baseline/qa_stress_test.py exited with code {ret3.returncode}"
        print("✔ baseline/qa_stress_test.py passed (code 0).")

        # 5. Run evaluation analysis pipeline
        print("\n[5/5] Verifying evaluation analysis pipeline...")
        ret4 = subprocess.run([sys.executable, "evaluation/analyze.py", "--mock"], cwd=str(REPO_ROOT))
        assert ret4.returncode == 0, f"evaluation/analyze.py exited with code {ret4.returncode}"
        print("✔ evaluation/analyze.py passed (code 0).")

        print("\n" + "=" * 70)
        print("ALL VYRO-X VERIFICATION SUITES COMPLETED WITH ZERO ERRORS (EXIT CODE 0)!")
        print("=" * 70)

    finally:
        print("\nTerminating test server...")
        proc.terminate()
        try:
            proc.wait(timeout=4)
        except Exception:
            proc.kill()
        print("✔ Test server stopped cleanly.")

if __name__ == "__main__":
    main()
