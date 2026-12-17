#!/usr/bin/env python3
"""Namespace prefixes must not be ontology version IRIs.

owl:imports pins UCO/CASE to version IRIs such as
<https://ontology.unifiedcyberontology.org/uco/core/1.5.0>. Used as a prefix,
that IRI turns uco-core:name into .../uco/core/1.5.0name, which no ontology
defines. The file still parses, so nothing else reports it.
"""

import glob
import json
import os
import re
import unittest

os.chdir(os.path.join(os.path.dirname(__file__), ".."))

VERSION_SUFFIX = r"/\d+\.\d+\.\d+"
TURTLE_PREFIX = re.compile(r"(?:@prefix|PREFIX)\s+[\w-]*:\s*<([^>]*" + VERSION_SUFFIX + r")>", re.I)

SEARCH_DIRS = ["ontology", "examples_knowledge_graphs", "example_SPARQL_queries", "analytics_demonstration"]


def files(*patterns):
    for d in SEARCH_DIRS:
        for p in patterns:
            yield from glob.glob(os.path.join(d, "**", p), recursive=True)


def context_iris(node):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "@context" or isinstance(v, (dict, list)):
                yield from context_iris(v)
            elif isinstance(v, str):
                yield v
    elif isinstance(node, list):
        for v in node:
            yield from context_iris(v)


class TestNamespacePrefixes(unittest.TestCase):
    def test_turtle_and_sparql_prefixes(self):
        bad = []
        for path in sorted(files("*.ttl", "*.rq", "*.sparql")):
            with open(path, encoding="utf-8") as f:
                for n, line in enumerate(f, 1):
                    for iri in TURTLE_PREFIX.findall(line):
                        bad.append(f"{path}:{n}: {iri}")
        self.assertEqual(bad, [], "version IRI used as a namespace prefix:\n" + "\n".join(bad))

    def test_jsonld_context_prefixes(self):
        bad = []
        for path in sorted(list(files("*.jsonld")) + glob.glob(os.path.join("contexts", "*.jsonld"))):
            with open(path, encoding="utf-8") as f:
                doc = json.load(f)
            ctx = doc.get("@context", {}) if isinstance(doc, dict) else {}
            for iri in context_iris(ctx):
                if re.search(VERSION_SUFFIX + r"$", iri):
                    bad.append(f"{path}: {iri}")
        self.assertEqual(bad, [], "version IRI used as a JSON-LD prefix:\n" + "\n".join(bad))


if __name__ == "__main__":
    unittest.main()
