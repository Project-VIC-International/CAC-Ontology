"""Content-locked sources for reference validation (CAC #84)."""
import hashlib
import json
from pathlib import Path
import urllib.request

CACHE = Path(__file__).parent / ".cache" / "upstream"
LOCK = Path(__file__).with_name("upstream-sha256.json")

CHECKED_NAMESPACES = (
    "https://cacontology.projectvic.org",
    "https://ontology.unifiedcyberontology.org/",
    "https://ontology.caseontology.org/",
    "http://purl.org/nemo/gufo#",
)

UCO_MODULES = [
    "action", "analysis", "configuration", "core", "identity", "location", "marking",
    "observable", "pattern", "role", "time", "tool", "types", "victim", "vocabulary",
]
UPSTREAM = {
    **{
        f"uco-{m}.ttl": f"https://raw.githubusercontent.com/ucoProject/UCO/1.5.0/ontology/uco/{m}/{m}.ttl"
        for m in UCO_MODULES
    },
    "case-master.ttl": "https://raw.githubusercontent.com/casework/CASE/1.5.0/ontology/master/case.ttl",
    "uco-co.ttl": "https://raw.githubusercontent.com/ucoProject/UCO/1.5.0/ontology/co/co.ttl",
    "case-investigation.ttl": "https://raw.githubusercontent.com/casework/CASE/1.5.0/ontology/investigation/investigation.ttl",
    "case-vocabulary.ttl": "https://raw.githubusercontent.com/casework/CASE/1.5.0/ontology/vocabulary/vocabulary.ttl",
    "gufo.ttl": "https://raw.githubusercontent.com/nemo-ufes/gufo/v1.0.0/gufo.ttl",
}


def verify(name, content, digest):
    if hashlib.sha256(content).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch for {name}. Check upstream and local cache.")


def fetch_upstream():
    digests = json.loads(LOCK.read_text(encoding="utf-8"))
    if digests.keys() != UPSTREAM.keys():
        raise ValueError("Upstream inventory and digest lock disagree")
    CACHE.mkdir(parents=True, exist_ok=True)
    for name, url in UPSTREAM.items():
        path = CACHE / name
        if path.exists():
            verify(name, path.read_bytes(), digests[name])
        else:
            with urllib.request.urlopen(url, timeout=60) as response:
                data = response.read()
            verify(name, data, digests[name])
            path.write_bytes(data)
        yield path
