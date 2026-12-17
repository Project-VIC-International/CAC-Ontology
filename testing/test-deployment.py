#!/usr/bin/env python3
"""Run CAC release validation or verify resolved Compose image references."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
COMPOSE = ROOT / "testing" / "docker-compose.yaml"
GATE = ROOT / "testing" / "validate_release.py"
REQUIREMENTS = ROOT / "testing" / "requirements.txt"


def check_compose(service):
    """Render the selected profile without pulling images or starting services."""
    command = ["docker", "compose", "-f", str(COMPOSE)]
    expected = {"pyshacl"}
    if service != "pyshacl":
        command.extend(["--profile", service])
        expected.add(service)
    raw = subprocess.check_output(command + ["config", "--format", "json"], cwd=ROOT)
    services = json.loads(raw)["services"]
    if set(services) != expected:
        raise ValueError(f"Unexpected active services: {sorted(services)}")
    for name, spec in services.items():
        image = spec.get("image", "")
        if "unconfigured.invalid/" in image or not re.fullmatch(
            r"[^@\s]+@sha256:[a-f0-9]{64}", image
        ):
            raise ValueError(f"Configure a reviewed repository and SHA-256 digest for {name}")
        print(f"{name}: {image}")
    return 0


def run_gate(container):
    if not container:
        return subprocess.call([sys.executable, str(GATE)], cwd=ROOT)
    subprocess.run([sys.executable, "-I", "testing/audit_dependencies.py"],
                   check=True, cwd=ROOT)
    # Install into temporary, unprivileged storage. No writes to the checkout.
    with TemporaryDirectory(prefix="cac-wheels-") as target:
        subprocess.run(
            [sys.executable, "-I", "-m", "pip", "--isolated", "install",
             "--disable-pip-version-check", "--no-cache-dir", "--require-hashes",
             "--only-binary=:all:", "--target", target, "-r", str(REQUIREMENTS)],
            check=True, cwd=ROOT,
        )
        return subprocess.call(
            [sys.executable, str(GATE)], cwd=ROOT,
            env={**os.environ, "PYTHONPATH": target, "PYTHONNOUSERSITE": "1"},
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--container", action="store_true", help="install locked wheels and run the gate")
    mode.add_argument("--check-compose", choices=("pyshacl", "fuseki", "graphdb", "robot"))
    args = parser.parse_args()
    if sys.version_info[:2] not in {(3, 13), (3, 14)} or sys.version_info.releaselevel != "final":
        parser.error("CAC validation requires a stable Python 3.13 or 3.14 interpreter")
    try:
        if args.check_compose:
            return check_compose(args.check_compose)
        return run_gate(args.container)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        print(f"Deployment check failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
