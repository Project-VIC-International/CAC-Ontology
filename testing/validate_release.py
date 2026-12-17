"""Single release gate for local runs and GitHub Actions."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    if sys.version_info[:2] not in {(3, 13), (3, 14)} or sys.version_info.releaselevel != "final":
        raise SystemExit("The release gate requires stable Python 3.13 or 3.14.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parallel", action="store_true", help="Run isolated processes on CI")
    args = parser.parse_args()
    checks = (
        ["testing/final_validation.py"],
        ["testing/check_undefined_terms.py", "--no-baseline"],
        ["testing/shacl_validation.py"],
        ["testing/example_profiles.py"],
        ["-m", "unittest", "discover", "-s", "testing", "-p", "test_*.py", "-v"],
    )
    def execute(command):
        print(">>>", *command, flush=True)
        result = subprocess.run([sys.executable, *command], cwd=ROOT,
                                env={**os.environ, "PYTHONUTF8": "1"})
        return result.returncode

    if args.parallel:
        # Populate the verified cache once before launching concurrent readers.
        from upstream import fetch_upstream
        list(fetch_upstream())
        checks = tuple(reversed(checks))
    with ThreadPoolExecutor(max_workers=3 if args.parallel else 1) as pool:
        failed = [" ".join(cmd) for cmd, rc in zip(checks, pool.map(execute, checks)) if rc]
    for name in failed:
        print("FAILED", name, file=sys.stderr)
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
