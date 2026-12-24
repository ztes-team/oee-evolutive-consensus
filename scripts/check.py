"""Every check of the repository with one command: the tests, then every registered study computed again
and compared with its stored results.

    python scripts/check.py

It prints one line per step and ends with the number of steps that failed (0 when all pass).
"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def steps():
    yield "tests", [sys.executable, "-m", "pytest", "-q"]
    for run in sorted((ROOT / "experiments").glob("*/run.py")):
        yield f"study {run.parent.name}", [sys.executable, str(run), "--check"]


def main():
    failed = 0
    for name, command in steps():
        start = time.time()
        r = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        ok = r.returncode == 0
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name:34} {time.time() - start:6.1f} s")
        if not ok:
            print((r.stdout + r.stderr)[-3000:])
    print(f"{failed} of the steps failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
