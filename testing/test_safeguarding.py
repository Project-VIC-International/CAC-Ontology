"""Validate 3.2.0 safeguarding, prevention and enterprise examples without inference."""

import json
from pathlib import Path
import unittest

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF, RDFS, URIRef, XSD
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[1]
CAC = Namespace("https://cacontology.projectvic.org#")
SPINE = Namespace("https://cacontology.projectvic.org/core#")
LEGAL = Namespace("https://cacontology.projectvic.org/legal-outcomes#")
ENT = Namespace("https://cacontology.projectvic.org/extremist-enterprises#")
PREV = Namespace("https://cacontology.projectvic.org/prevention#")
CORE = Namespace("https://ontology.unifiedcyberontology.org/uco/core/")
GUFO = Namespace("http://purl.org/nemo/gufo#")
EX = Namespace("https://example.org/disruption/")
PEER = Namespace("https://example.org/enterprise/")
CATALOG = Namespace("https://example.org/prevention/")


def example(name):
    return Graph().parse(ROOT / "examples_knowledge_graphs" / f"{name}-example.ttl")


def query(graph, name):
    return graph.query((ROOT / "example_SPARQL_queries" / f"{name}.rq").read_text(encoding="utf-8"))


class TestSafeguarding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shapes = Graph()
        for module in ("core", "core-spine", "legal-outcomes", "prevention", "extremist-enterprises"):
            cls.shapes.parse(ROOT / "ontology" / f"cacontology-{module}-shapes.ttl")

    def check(self, graph, path=None, shape=None):
        valid, report, messages = validate(graph, shacl_graph=self.shapes, inference="none")
        self.assertEqual(valid, path is None and shape is None, messages)
        if path:
            self.assertIn(path, set(report.objects(None, SH.resultPath)), messages)
        if shape:
            self.assertIn(shape, set(report.objects(None, SH.sourceShape)), messages)

    def test_incident_and_protective_order_query(self):
        graph = example("safeguarding")
        self.check(graph)
        rows = list(query(graph, "safeguarding"))
        self.assertEqual(rows, [(
            EX.child, EX.incident, EX.order,
            graph.value(EX["term"], CORE.statement), graph.value(EX.report, CORE.statement),
        )])
        self.assertFalse(any(graph.subjects(RDF.type, CAC.OffenderRole)))
        ontology = Graph().parse(ROOT / "ontology/cacontology-core.ttl")
        self.assertIn((CAC.ChildCriminalExploitationEvent, RDFS.subClassOf, SPINE.ExploitationEvent), ontology)
        self.assertIn((CAC.CoercedParticipantRole, RDFS.subClassOf, SPINE.Role), ontology)
        parents = set(ontology.transitive_objects(CAC.CoercedParticipantRole, RDFS.subClassOf))
        self.assertNotIn(CAC.OffenderRole, parents)

    def test_coercion_requires_event_and_excludes_offender_typing(self):
        graph = example("safeguarding")
        graph.remove((EX.coerced, CAC.participatesInEvent, None))
        self.check(graph, path=CAC.participatesInEvent)
        graph = example("safeguarding")
        graph.add((EX.coerced, RDF.type, CAC.OffenderRole))
        self.check(graph, shape=CAC.CoercedParticipantRoleShape)
        graph = example("safeguarding")
        graph.remove((EX.incident, RDFS.label, None))
        self.check(graph, path=RDFS.label)

    def test_order_dates_parties_duration_and_statement(self):
        for path, value in (
            (LEGAL.effectiveUntil, Literal("2025-01-01T00:00:00Z", datatype=XSD.dateTime)),
            (LEGAL.instrumentDuration, Literal("-P1D", datatype=XSD.duration)),
            (LEGAL.protectedPerson, EX.court),
            (LEGAL.instrumentIssuer, Literal("no linked issuer")),
            (LEGAL.isInterim, Literal("true")),
            (LEGAL.instrumentTerm, EX.court),
        ):
            with self.subTest(path=path):
                graph = example("safeguarding")
                graph.set((EX.order, path, value))
                expected = LEGAL.effectiveFrom if path == LEGAL.effectiveUntil else path
                self.check(graph, path=expected)
        graph = example("safeguarding")
        graph.remove((EX.report, CORE.statement, None))
        self.check(graph, path=LEGAL.reportedBreach)

    def test_order_jsonld_range_coercion(self):
        context = json.loads((ROOT / "contexts/cacontology-legal-outcomes.jsonld").read_text(encoding="utf-8"))
        document = dict(context, **{
            "@id": str(EX.order), "@type": "PreventiveOrder", "protectedPerson": str(EX.child),
            "instrumentDuration": "P14D", "effectiveFrom": "2026-02-05T12:00:00Z", "isInterim": True,
        })
        graph = Graph().parse(data=json.dumps(document), format="json-ld")
        self.assertIn((EX.order, RDF.type, LEGAL.PreventiveOrder), graph)
        self.assertIn((EX.order, LEGAL.protectedPerson, EX.child), graph)
        for path, datatype in ((LEGAL.instrumentDuration, XSD.duration),
                               (LEGAL.effectiveFrom, XSD.dateTime), (LEGAL.isInterim, XSD.boolean)):
            self.assertEqual(graph.value(EX.order, path).datatype, datatype)

    def test_audiences(self):
        graph = example("prevention-audiences")
        self.check(graph)
        self.assertEqual({(str(row.name), str(row.audience)) for row in query(graph, "prevention-audiences")}, {
            ("IWF Think Before You Share resources for adults", "parents"),
            ("IWF Think Before You Share resources for adults", "educators"),
            ("NeedHelpNow.ca", "youth"), ("NeedHelpNow.ca", "victim_survivor"),
        })
        graph.add((CATALOG.iwf, RDF.type, PREV.SafetyGuideline))
        graph.add((CATALOG["need-help-now"], RDF.type, PREV.PreventionMaterial))
        self.check(graph)
        graph.add((CATALOG.iwf, PREV.targetAudience, Literal("misspelled")))
        self.check(graph, path=PREV.targetAudience)
        graph.remove((CATALOG.iwf, PREV.targetAudience, None))
        self.check(graph, path=PREV.targetAudience)

    def test_peer_enterprise_counts_and_scope(self):
        graph = example("peer-enterprise")
        self.check(graph)
        ontology = Graph().parse(ROOT / "ontology/cacontology-extremist-enterprises.ttl")
        # gUFO membership runs from member to collection, opposite to hasMember.
        self.assertNotIn((ENT.hasMember, RDFS.subPropertyOf, GUFO.isCollectionMemberOf), ontology)
        rows = list(query(graph, "peer-enterprise"))
        self.assertEqual({row.member for row in rows}, {PEER.a, PEER.b, PEER.c, PEER.d})
        self.assertEqual(len(set(graph.objects(PEER.group, ENT.hasExploitationRelation))), 2)
        self.assertTrue(all(row.begin and row.end and isinstance(row.law, URIRef) for row in rows))
        graph.add((PEER.group, ENT.leadershipCount, Literal(0, datatype=XSD.nonNegativeInteger)))
        self.check(graph)
        graph.remove((PEER.group, ENT.hasMember, None))
        graph.add((PEER.group, ENT.hasMember, PEER.a))
        self.check(graph, path=ENT.hasMember)
        graph = example("peer-enterprise")
        graph.remove((PEER.group, ENT.hasExploitationRelation, None))
        self.check(graph, path=ENT.hasExploitationRelation)

    def test_structured_enterprise(self):
        graph = example("peer-enterprise")
        graph.add((PEER.group, ENT.hasHierarchy, PEER.org))
        graph.add((PEER.org, RDF.type, ENT.EnterpriseHierarchy))
        self.check(graph)
        graph.add((PEER.group, ENT.leadershipCount, Literal(3, datatype=XSD.nonNegativeInteger)))
        self.check(graph, shape=ENT.EnterpriseHierarchyBusinessRule)
        graph.add((PEER.org, RDF.type, ENT.LeadershipStructure))
        graph.add((PEER.group, ENT.hasLeadershipRelation, PEER.leaders))
        self.check(graph, path=ENT.hasLeadershipRelation)
        graph.add((PEER.leaders, RDF.type, GUFO.Relator))
        graph.add((PEER.leaders, GUFO.mediates, PEER.a))
        graph.add((PEER.leaders, GUFO.mediates, PEER.b))
        self.check(graph)
        graph.add((PEER.group, ENT.hasHierarchy, PEER.org2))
        graph.add((PEER.org2, RDF.type, ENT.EnterpriseHierarchy))
        graph.add((PEER.org2, RDF.type, ENT.LeadershipStructure))
        self.check(graph, path=ENT.hasHierarchy)


if __name__ == "__main__":
    unittest.main()
