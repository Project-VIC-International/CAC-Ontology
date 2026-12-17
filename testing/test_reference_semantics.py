"""Behavioral checks for #67 and #68 beyond the declaration audit."""
from pathlib import Path
import unittest

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF, RDFS, SH, XSD

ONTOLOGY = Path(__file__).resolve().parents[1] / "ontology"
CAC = Namespace("https://cacontology.projectvic.org#")
SPINE = Namespace("https://cacontology.projectvic.org/core#")
F = Namespace("https://cacontology.projectvic.org/forensics#")
PRODUCTION = Namespace("https://cacontology.projectvic.org/production#")
ABDUCTION = Namespace("https://cacontology.projectvic.org/abduction#")
UCO = Namespace("https://ontology.unifiedcyberontology.org/uco/core/")
ACTION = Namespace("https://ontology.unifiedcyberontology.org/uco/action/")
ROLE = Namespace("https://ontology.unifiedcyberontology.org/uco/role/")
GUFO = Namespace("http://purl.org/nemo/gufo#")
EX = Namespace("urn:example:custody:")


def module(name):
    return Graph().parse(ONTOLOGY / f"cacontology-{name}.ttl")


def timestamp(hour, datatype=XSD.dateTime):
    return Literal(f"2026-01-01T{hour:02d}:00:00Z", datatype=datatype)


def custody_step(graph, step, sender, recipient, reason, start, end, item=EX.item):
    graph.add((step, RDF.type, F.ChainOfCustodyAction))
    graph.add((sender, RDF.type, UCO.UcoObject))
    graph.add((recipient, RDF.type, UCO.UcoObject))
    graph.add((step, F.performedBy, sender))
    graph.add((step, F.custodyTransferredFrom, sender))
    graph.add((step, F.custodyTransferredTo, recipient))
    graph.add((step, F.custodyReason, Literal(reason)))
    graph.add((step, GUFO.hasBeginPointInXSDDateTimeStamp, timestamp(start, XSD.dateTimeStamp)))
    graph.add((step, ACTION.object, item))
    graph.add((step, ACTION.startTime, timestamp(start)))
    graph.add((step, ACTION.endTime, timestamp(end)))


class ReferenceSemantics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.custody = module("forensics-shapes")
        cls.abduction = module("stranger-abduction-shapes")

    def check(self, graph, shapes, *, violation=None):
        conforms, report, message = validate(graph, shacl_graph=shapes)
        if violation is None:
            self.assertTrue(conforms, message)
        else:
            self.assertFalse(conforms, message)
            sources = set(report.objects(None, SH.sourceShape)) | set(report.objects(None, SH.resultPath))
            self.assertIn(violation, sources, message)

    def test_action_and_role_hierarchy(self):
        schema = module("core-spine") + module("core") + module("production")
        for term in (CAC.ChildSexualAbuseEvent, PRODUCTION.ProductionOffense):
            parents = set(schema.transitive_objects(term, RDFS.subClassOf))
            self.assertIn(ACTION.Action, parents)
            self.assertIn(SPINE.ExploitationEvent, parents)
        for term in (CAC.VictimRole, CAC.OffenderRole, PRODUCTION.Producer, PRODUCTION.ProductionVictim):
            self.assertIn(ROLE.Role, set(schema.transitive_objects(term, RDFS.subClassOf)))
        self.assertNotIn(ACTION.Action, set(schema.transitive_objects(SPINE.Event, RDFS.subClassOf)))

    def test_collection_and_transfer(self):
        g = Graph()
        custody_step(g, EX.a, EX.source, EX.collector, "collection", 8, 9)
        custody_step(g, EX.b, EX.collector, EX.store, "transfer", 9, 10)
        self.check(g, self.custody)
        g.set((EX.b, F.custodyReason, Literal("invented")))
        self.check(g, self.custody, violation=F.custodyReason)

    def test_only_action_timestamp_satisfies_required_start(self):
        g = Graph()
        custody_step(g, EX.a, EX.source, EX.collector, "collection", 8, 9)
        g.remove((EX.a, ACTION.startTime, None))
        g.add((EX.a, UCO.startTime, timestamp(8)))
        self.check(g, self.custody, violation=ACTION.startTime)

    def test_reversed_interval(self):
        g = Graph()
        custody_step(g, EX.a, EX.source, EX.collector, "collection", 9, 8)
        self.check(g, self.custody, violation=ACTION.startTime)

    def test_time_comparison_is_item_specific(self):
        g = Graph()
        custody_step(g, EX.a, EX.source, EX.collector, "collection", 8, 11)
        custody_step(g, EX.b, EX.collector, EX.store, "transfer", 9, 10, EX.other)
        self.check(g, self.custody)
        g.set((EX.b, ACTION.object, EX.item))
        self.check(g, self.custody, violation=F.ChainOfCustodyTemporalOrderingShape)

    def test_gap_between_steps(self):
        g = Graph()
        custody_step(g, EX.a, EX.source, EX.collector, "collection", 8, 9)
        custody_step(g, EX.b, EX.collector, EX.store, "transfer", 11, 12)
        self.check(g, self.custody, violation=F.ChainOfCustodyIntegrityBusinessRule)

    def test_partial_abduction_record_and_ordering(self):
        g = Graph()
        g.add((EX.event, RDF.type, ABDUCTION.StrangerAbduction))
        self.check(g, self.abduction)
        g.add((EX.event, ABDUCTION.abductionTime, timestamp(8)))
        g.add((EX.event, ABDUCTION.reportedTime, timestamp(9)))
        self.check(g, self.abduction)
        g.set((EX.event, ABDUCTION.reportedTime, timestamp(7)))
        self.check(g, self.abduction, violation=ABDUCTION.TemporalValidationShape)

