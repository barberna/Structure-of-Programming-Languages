# --- start AI code ---
"""Run Lab 6 inputs against independent expected output, with a timeout per case."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def main():
    cases = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
    failed = 0
    for case in cases:
        path = HERE / case["file"]
        source = path.read_text(encoding="utf-8")
        echo = source if source.endswith("\n") else source + "\n"
        try:
            result = subprocess.run(
                [sys.executable, "-B", str(ROOT / "src/plox.py"), str(path)],
                cwd=ROOT, text=True, capture_output=True, timeout=5,
            )
            expected_stdout = echo + case["stdout"]
            passed = (result.returncode == 0 and result.stdout == expected_stdout
                      and result.stderr == case["stderr"])
            if not passed:
                print("Expected stdout:", repr(expected_stdout))
                print("Actual stdout:  ", repr(result.stdout))
                print("Expected stderr:", repr(case["stderr"]))
                print("Actual stderr:  ", repr(result.stderr))
                print("Exit status:", result.returncode)
        except subprocess.TimeoutExpired:
            passed = False
            print("Timed out after 5 seconds")
        print(("PASS " if passed else "FAIL ") + case["file"])
        failed += not passed
    print(f"{len(cases) - failed}/{len(cases)} tests passed")
    return 1 if failed else 0

if __name__ == "__main__":
    raise SystemExit(main())
# --- end AI code ---
