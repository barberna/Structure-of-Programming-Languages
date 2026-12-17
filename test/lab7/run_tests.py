"""Run the PLox Lab 7 examples and compare their output and diagnostics."""
import json
from pathlib import Path
import subprocess
import sys


def main():
    lab = Path(__file__).resolve().parent
    root = lab.parents[1]
    cases = json.loads((lab / "expected.json").read_text(encoding="utf-8"))
    failures = 0

    for case in cases:
        path = lab / case["file"]
        source = path.read_text(encoding="utf-8")
        echo = source if source.endswith("\n") else source + "\n"
        try:
            result = subprocess.run(
                [sys.executable, "-B", str(root / "src" / "plox.py"), str(path)],
                cwd=root, text=True, capture_output=True, timeout=5,
            )
        except subprocess.TimeoutExpired:
            failures += 1
            print(f"FAIL {path.name} (timed out)")
            continue

        expected = (0, echo + case["stdout"], case["stderr"])
        actual = (result.returncode, result.stdout, result.stderr)
        if actual == expected:
            print(f"PASS {path.name}")
        else:
            failures += 1
            print(f"FAIL {path.name}")
            print(f"  Expected (status, stdout, stderr): {expected!r}")
            print(f"  Actual   (status, stdout, stderr): {actual!r}")

    print(f"{len(cases) - failures}/{len(cases)} tests passed")
    return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
