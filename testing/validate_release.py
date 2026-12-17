"""Single release gate for local runs and GitHub Actions."""
from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    checks = (
        ["testing/final_validation.py"],
        ["testing/check_undefined_terms.py", "--no-baseline"],
        ["testing/shacl_validation.py"],
        ["testing/example_profiles.py"],
        ["-m", "unittest", "discover", "-s", "testing", "-p", "test_*.py", "-v"],
    )
    failed = []
    for command in checks:
        print("\n>>>", *command, flush=True)
        result = subprocess.run([sys.executable, *command], cwd=ROOT,
                                env={**os.environ, "PYTHONUTF8": "1"})
        if result.returncode:
            failed.append(" ".join(command))
    for name in failed:
        print("FAILED", name, file=sys.stderr)
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
