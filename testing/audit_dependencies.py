"""Fail closed on unsupported runtimes, withdrawn distributions and PyPI advisories."""
import datetime as dt
import json
from pathlib import Path
import re
import sys
import time
from urllib.request import Request, urlopen

# CPython security-support boundaries. Review alongside the CI matrix.
EOL = {(3, 13): dt.date(2029, 10, 1), (3, 14): dt.date(2030, 10, 1)}
PIN = re.compile(r"([a-zA-Z0-9_.-]+)==([a-zA-Z0-9_.+!-]+)((?: --hash=sha256:[0-9a-f]{64})+)")


def read(url, media="application/json"):
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={"Accept": media}), timeout=30) as response:
                return json.load(response)
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def check(name, version, hashes):
    norm = re.sub(r"[-_.]+", "-", name.lower())
    index = read(f"https://pypi.org/simple/{norm}/", "application/vnd.pypi.simple.v1+json")
    status = index["project-status"]["status"]
    release = read(f"https://pypi.org/pypi/{norm}/{version}/json")
    if status != "active" or release["info"]["yanked"]:
        raise ValueError(f"{name} {version}: inactive project or withdrawn release")
    advisories = [v["id"] for v in release["vulnerabilities"] if not v.get("withdrawn")]
    if advisories:
        raise ValueError(f"{name} {version}: {advisories}")
    allowed = {f["digests"]["sha256"] for f in release["urls"]
               if not f["yanked"] and f["packagetype"] == "bdist_wheel"}
    if not hashes or not hashes <= allowed:
        raise ValueError(f"{name} {version}: unknown or withdrawn wheel")
    print(f"{name} {version}: active, verified wheel hashes, no current PyPI advisories")


def main(paths):
    if sys.version_info[:2] not in EOL or dt.date.today() >= EOL[sys.version_info[:2]]:
        raise SystemExit("Use a supported Project VIC Python version (3.13 or 3.14).")
    for path in paths:
        count = 0
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            match = PIN.fullmatch(line)
            if not match:
                raise ValueError(f"{path}: expected a pinned and hashed wheel")
            name, version, digests = match.groups()
            check(name, version, set(re.findall(r"sha256:([0-9a-f]{64})", digests)))
            count += 1
        if count == 0:
            raise ValueError(f"Empty dependency lock {path}")


if __name__ == "__main__":
    main(sys.argv[1:] or [Path(__file__).with_name("requirements.txt")])
