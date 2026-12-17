#!/usr/bin/env python3
"""Report vocabulary terms used in data graphs that no loaded ontology defines.

RDF parsing accepts any IRI, so a misspelled or never-declared term parses and
is skipped by every shape. This lists each predicate and rdf:type object in a
CAC, UCO, CASE or gUFO namespace that the ontology closure does not define.

case_validate (CASE-Utilities-Python) runs the same check for UCO and CASE
IRIs only. This script extends it to the CAC namespaces.

The closure is every ontology/*.ttl file plus the pinned UCO 1.5.0,
CASE 1.5.0 and gUFO 1.0.0 releases, fetched once into testing/.cache/.

Usage:
  python3 testing/check_undefined_terms.py                      # examples, compared to baseline
  python3 testing/check_undefined_terms.py FILE.ttl ...         # specific files
  python3 testing/check_undefined_terms.py --no-baseline        # report every undefined term
  python3 testing/check_undefined_terms.py --write-baseline     # record current state

Exit status is 1 when a file uses an undefined term that the baseline does not list.
"""

import argparse
import glob
import json
import os
import sys
import urllib.request

import rdflib
from rdflib import RDF, URIRef

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CACHE = os.path.join(REPO, "testing", ".cache", "upstream")
BASELINE = os.path.join(REPO, "testing", "undefined_terms_baseline.json")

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
    "case-investigation.ttl": "https://raw.githubusercontent.com/casework/CASE/1.5.0/ontology/investigation/investigation.ttl",
    "case-vocabulary.ttl": "https://raw.githubusercontent.com/casework/CASE/1.5.0/ontology/vocabulary/vocabulary.ttl",
    "gufo.ttl": "https://raw.githubusercontent.com/nemo-ufes/gufo/v1.0.0/gufo.ttl",
}


def fetch_upstream():
    os.makedirs(CACHE, exist_ok=True)
    paths = []
    for name, url in UPSTREAM.items():
        path = os.path.join(CACHE, name)
        if not os.path.exists(path):
            with urllib.request.urlopen(url, timeout=60) as r, open(path, "wb") as f:
                f.write(r.read())
        paths.append(path)
    return paths


def defined_terms():
    g = rdflib.Graph()
    for path in glob.glob(os.path.join(REPO, "ontology", "*.ttl")) + fetch_upstream():
        g.parse(path, format="turtle")
    return {s for s in g.subjects() if isinstance(s, URIRef)}


def default_files():
    patterns = ["examples_knowledge_graphs/*.ttl", "analytics_demonstration/**/*.ttl"]
    return sorted(p for pat in patterns for p in glob.glob(os.path.join(REPO, pat), recursive=True))


def undefined_in(path, defined):
    data = rdflib.Graph()
    data.parse(path, format="turtle")
    local = set(data.subjects())  # terms a file declares for itself
    used = set(data.predicates()) | set(data.objects(None, RDF.type))
    return sorted(
        str(t) for t in used
        if isinstance(t, URIRef)
        and str(t).startswith(CHECKED_NAMESPACES)
        and t not in defined
        and t not in local
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="*")
    ap.add_argument("--no-baseline", action="store_true")
    ap.add_argument("--write-baseline", action="store_true")
    args = ap.parse_args()

    files = [os.path.abspath(f) for f in args.files] or default_files()
    defined = defined_terms()
    baseline = {}
    if not args.no_baseline and not args.write_baseline and os.path.exists(BASELINE):
        with open(BASELINE, encoding="utf-8") as f:
            baseline = json.load(f)

    report, new = {}, 0
    for path in files:
        rel = os.path.relpath(path, REPO)
        terms = undefined_in(path, defined)
        if terms:
            report[rel] = terms
        known = set(baseline.get(rel, []))
        for t in terms:
            if t not in known:
                new += 1
                print(f"{rel}: undefined term {t}")

    uses = sum(len(v) for v in report.values())
    distinct = len({t for v in report.values() for t in v})
    print(f"\n{uses} undefined term uses ({distinct} distinct IRIs) in {len(report)}/{len(files)} files.")
    if baseline:
        print(f"{new} not in baseline.")

    if args.write_baseline:
        with open(BASELINE, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=1, sort_keys=True)
            f.write("\n")
        print(f"Wrote {os.path.relpath(BASELINE, REPO)}.")
        return 0
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
