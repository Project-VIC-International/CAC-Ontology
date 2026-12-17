#!/usr/bin/env python3
"""SPARQL rules must be CONSTRUCT queries with declared prefixes."""

import glob
import os
import unittest

os.chdir(os.path.join(os.path.dirname(__file__), ".."))

from rdflib import RDF, Graph, Namespace, URIRef
from rdflib.namespace import OWL
from rdflib.plugins.sparql import prepareQuery

SH = Namespace("http://www.w3.org/ns/shacl#")
HOTLINE = Namespace("https://cacontology.projectvic.org/hotlines#")
DEFAULTS = {
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "rdfs": "http://www.w3.org/2000/01/rdf-schema#",
    "owl": "http://www.w3.org/2002/07/owl#",
}

# The other 40 rules still have the ';' / '.' grammar errors in #47 and #57.
PARSABLE_RULES = 19
SYNTAX_RULES = 40


def prefixes_for(shapes, rule):
    """Prefix map pySHACL builds for a rule: rdf/rdfs/owl plus sh:declare."""
    pre = dict(DEFAULTS)
    ontologies = set(shapes.subjects(RDF.type, OWL.Ontology))
    graph_declares = set()
    for ontology in ontologies:
        graph_declares.update(shapes.objects(ontology, SH.declare))
    for prefixes_node in shapes.objects(rule, SH.prefixes):
        local = set(shapes.objects(prefixes_node, SH.declare))
        declares = local if local and prefixes_node in ontologies else graph_declares | local
        for declare in declares:
            name = shapes.value(declare, SH.prefix)
            namespace = shapes.value(declare, SH.namespace)
            pre[str(name)] = str(namespace)
    return pre


class SparqlRuleConstructTest(unittest.TestCase):
    def test_rules_are_construct_queries_with_declared_prefixes(self):
        parsed = 0
        syntax = 0
        rules = 0
        for path in sorted(glob.glob("ontology/*-shapes.ttl")):
            shapes = Graph()
            shapes.parse(path)
            for rule in shapes.subjects(RDF.type, SH.SPARQLRule):
                body = shapes.value(rule, SH.construct)
                self.assertIsNotNone(body, path)
                text = str(body).lstrip()
                self.assertTrue(text.startswith("CONSTRUCT"), path)
                self.assertFalse(text.startswith("INSERT"), path)
                rules += 1
                prologue = "".join(
                    f"PREFIX {name}: <{iri}>\n" for name, iri in prefixes_for(shapes, rule).items()
                )
                try:
                    prepareQuery(prologue + text.replace("$this", "?this"))
                except Exception as exc:
                    message = str(exc).split("\n")[0]
                    self.assertFalse(
                        message.startswith("Unknown namespace prefix"),
                        f"{path}: {message}",
                    )
                    syntax += 1
                else:
                    parsed += 1
        self.assertEqual(rules, PARSABLE_RULES + SYNTAX_RULES)
        self.assertEqual(parsed, PARSABLE_RULES)
        self.assertEqual(syntax, SYNTAX_RULES)

    def test_hotline_capability_rule_constructs_an_error(self):
        shapes = Graph()
        shapes.parse("ontology/cacontology-hotlines-shapes.ttl")
        rule = shapes.value(HOTLINE.HotlineOrganizationShape, SH.rule)
        body = str(shapes.value(rule, SH.construct))
        prologue = "".join(
            f"PREFIX {name}: <{iri}>\n" for name, iri in prefixes_for(shapes, rule).items()
        )
        org = URIRef("http://example.org/hotline")
        data = Graph()
        data.add((org, RDF.type, HOTLINE.HotlineOrganization))
        result = data.query(prologue + body, initBindings={"this": org})
        self.assertEqual(result.type, "CONSTRUCT")
        self.assertIn((org, RDF.type, HOTLINE.OrganizationalError), list(result.graph))


if __name__ == "__main__":
    unittest.main()
