"""Negative fixtures for #67, #68, #81 and #82 plus source checks for new terms."""
from pathlib import Path
import json
import unittest
from urllib.parse import urlparse

from rdflib import Graph, Namespace, OWL, RDF, RDFS, SH, URIRef
from rdflib.namespace import DCTERMS

from check_undefined_terms import ROOT, Vocabulary, CLASSES, PROPERTIES
from query_terms import collection
from upstream import verify

CAC = Namespace("https://cacontology.projectvic.org#")
ACTION = Namespace("https://ontology.unifiedcyberontology.org/uco/action/")
NS = """@prefix cac: <https://cacontology.projectvic.org#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
"""


class TestReferenceIntegrity(unittest.TestCase):
    def setUp(self):
        self.vocab = Vocabulary()
        self.vocab.register(Graph().parse(data=NS + """
            cac:Case a owl:Class . cac:links a owl:ObjectProperty .
        """, format="turtle"))

    def errors(self, text, schema=False):
        graph = Graph().parse(data=NS + text, format="turtle")
        return sorted(self.vocab.audit(graph, schema=schema))

    def test_roles_and_local_self_declarations(self):
        self.assertFalse(self.errors("<urn:x> a cac:Case ; cac:links <urn:y> ."))
        for triple in (
            "<urn:x> a cac:links .", "<urn:x> cac:Case 1 .", "<urn:x> a cac:case .",
            "cac:fake a owl:Class . <urn:x> a cac:fake .",
            "<urn:x> <https://ontology.unifiedcyberontology.org/uco/action/1.5.0startTime> 1 .",
        ):
            with self.subTest(triple=triple):
                self.assertTrue(self.errors(triple))

    def test_declarations_cannot_spoof_upstream(self):
        self.vocab.register(Graph().add((ACTION.usesTool, RDF.type, OWL.ObjectProperty)))
        self.assertTrue(list(self.vocab.check(ACTION.usesTool, "property")))

    def test_schema_paths_and_ontology_references(self):
        for text in (
            "cac:Case rdfs:subClassOf cac:Ghost .",
            "cac:links rdfs:range [ owl:unionOf (cac:Case cac:Ghost) ] .",
            "[] sh:targetClass cac:links .", "[] sh:path cac:Case .",
            "[] sh:class cac:Ghost .", "[] sh:targetSubjectsOf cac:ghost .",
            "[] sh:path (cac:links [ sh:inversePath cac:ghost ]) .",
            "[] sh:path [ sh:alternativePath (cac:links [ sh:zeroOrMorePath cac:ghost ]) ] .",
            "[] owl:imports <https://cacontology.projectvic.org/fake/3.2.0> .",
        ):
            with self.subTest(text=text):
                self.assertTrue(self.errors(text, schema=True))

    def test_queries_and_tampered_cache(self):
        for body in ("?s cac:ghost ?o", "?s cac:links/cac:ghost ?o",
                     "?s a ?c FILTER NOT EXISTS { ?s a cac:Ghost }"):
            query = "PREFIX cac: <https://cacontology.projectvic.org#>\nSELECT * WHERE { " + body + " }"
            self.assertTrue(list(self.vocab.queries(collection(query))), body)
        with self.assertRaises(ValueError):
            verify("fake.ttl", b"changed", "0" * 64)

    def test_vocabulary_compatibility_and_sources(self):
        # Snapshot only protects previously declared identifiers. It cannot authorize
        # a reference, which must resolve independently in the current release.
        legacy = json.loads(Path(__file__).with_name("v3.1-vocabulary.json").read_text(encoding="utf-8"))
        prior = {URIRef("https://cacontology.projectvic.org" + ns + key)
                 for ns, keys in legacy.items() for key in keys}
        self.assertEqual(len(prior), 4635)
        graph = Graph()
        for path in sorted((ROOT / "ontology").rglob("*.ttl")):
            if not path.name.endswith("-shapes.ttl"):
                graph.parse(path)
        current = {s for s, kind in graph.subject_objects(RDF.type) if kind in CLASSES | PROPERTIES
                   and isinstance(s, URIRef) and str(s).startswith("https://cacontology.projectvic.org")}
        self.assertFalse(prior - current, f"Review removed declarations: {sorted(prior-current)}")
        for term in sorted(current - prior):
            with self.subTest(term=term):
                for attr in (RDFS.label, RDFS.comment):
                    self.assertTrue(any(str(t).strip() for t in graph.objects(term, attr)), attr)
                sources = list(graph.objects(term, DCTERMS.source))
                self.assertTrue(sources, "Cite a specification, design decision or prior use")
                for source in sources:
                    self.assertIsInstance(source, URIRef)
                    url = urlparse(str(source))
                    self.assertTrue(url.scheme in ("http", "https") and url.hostname, source)
                if (term, RDF.type, OWL.Class) in graph:
                    self.assertTrue(any(graph.objects(term, RDFS.subClassOf)), "missing parent")
                if (term, RDF.type, OWL.ObjectProperty) in graph or (term, RDF.type, OWL.DatatypeProperty) in graph:
                    self.assertTrue(any(graph.objects(term, RDFS.domain)), "missing domain")
                    self.assertTrue(any(graph.objects(term, RDFS.range)), "missing range")

