#!/usr/bin/env python3
"""SPARQL constraints bind the prefix names written in the query.

pySHACL prepends rdf, rdfs, and owl, then sh:declare nodes reached from
sh:prefixes. Turtle @prefix lines are not consulted. rdflib keeps one prefix
per namespace IRI, so two names for one IRI unbind the name the query uses.

"""

import glob
import os
import unittest

from rdflib import Graph, Namespace, OWL, RDF, URIRef
from rdflib.plugins.sparql import prepareQuery
import pyshacl

os.chdir(os.path.join(os.path.dirname(__file__), ".."))

SH = Namespace("http://www.w3.org/ns/shacl#")
PLAT = Namespace("https://cacontology.projectvic.org/platforms#")
DEFAULTS = {
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "rdfs": "http://www.w3.org/2000/01/rdf-schema#",
    "owl": "http://www.w3.org/2002/07/owl#",
}


def prefixes_for(shapes, constraint):
    """Prefix map pySHACL would prepend, plus a clash if two names share an IRI."""
    prefixes = dict(DEFAULTS)
    ontologies = set(shapes.subjects(RDF.type, OWL.Ontology))
    ontology_declares = set()
    for ontology in ontologies:
        ontology_declares.update(shapes.objects(ontology, SH.declare))
    for prefixes_node in shapes.objects(constraint, SH.prefixes):
        local = set(shapes.objects(prefixes_node, SH.declare))
        if local and prefixes_node in ontologies:
            declares = local
        else:
            declares = ontology_declares | local
        for declare in declares:
            name = shapes.value(declare, SH.prefix)
            namespace = shapes.value(declare, SH.namespace)
            if name is None or namespace is None:
                raise AssertionError(f"incomplete sh:declare on {constraint}")
            if str(name) in prefixes and prefixes[str(name)] != str(namespace):
                raise AssertionError(f"conflicting namespace for {name} on {constraint}")
            prefixes[str(name)] = str(namespace)
    owners = {}
    for name, namespace in prefixes.items():
        if namespace in owners and owners[namespace] != name:
            raise AssertionError(
                f"{name} and {owners[namespace]} both bind <{namespace}>"
            )
        owners[namespace] = name
    return prefixes


class TestShaclSparqlPrefixes(unittest.TestCase):
    def test_prefixes_still_bind_when_every_shapes_file_is_loaded_together(self):
        shapes = Graph()
        for path in sorted(glob.glob("ontology/*-shapes.ttl")):
            shapes.parse(path)
        for kind in (SH.select, SH.ask, SH.construct):
            for node, query in shapes.subject_objects(kind):
                with self.subTest(kind=kind, owner=next(shapes.subjects(None, node), node)):
                    prepareQuery(str(query), initNs=prefixes_for(shapes, node))

    def test_platform_operator_constraint_runs(self):
        shapes = Graph()
        shapes.parse("ontology/cacontology-platforms-shapes.ttl")
        data = Graph()
        data.add((URIRef("http://example.org/platform"), RDF.type, PLAT.SocialMediaPlatform))
        conforms, report, _ = pyshacl.validate(
            data, shacl_graph=shapes, inference="none", abort_on_first=False
        )
        self.assertFalse(conforms)
        messages = {str(message) for message in report.objects(None, SH.resultMessage)}
        self.assertIn(
            "Platform should have an associated electronic service provider operator.",
            messages,
        )


if __name__ == "__main__":
    unittest.main()
