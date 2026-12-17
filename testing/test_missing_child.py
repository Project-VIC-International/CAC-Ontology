"""Executable examples and counterexamples for the missing-child profile (#69–72)."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import unittest

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF, RDFS, OWL, XSD
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[1]
MC = Namespace("https://cacontology.projectvic.org/missing-child#")
MCS = Namespace("https://cacontology.projectvic.org/missing-child/shapes#")
EX = Namespace("https://example.org/missing-child/")
ACTION = Namespace("https://ontology.unifiedcyberontology.org/uco/action/")
CORE = Namespace("https://ontology.unifiedcyberontology.org/uco/core/")
CASE = Namespace("https://ontology.caseontology.org/case/investigation/")
PHYSICAL = Namespace("https://cacontology.projectvic.org/physical#")


class TestMissingChild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shapes = Graph().parse(ROOT / "ontology/cacontology-missing-child-shapes.ttl")
        cls.ontology = Graph().parse(ROOT / "ontology/cacontology-missing-child.ttl")

    def setUp(self):
        self.data = Graph().parse(ROOT / "examples_knowledge_graphs/missing-child-response.ttl")

    def check(self, focus=None, severity=SH.Violation, source=None):
        conforms, report, details = validate(self.data, shacl_graph=self.shapes)
        if focus is None:
            self.assertTrue(conforms, details)
            return
        self.assertFalse(conforms, details)
        self.assertTrue(any(
            (result, SH.resultSeverity, severity) in report and
            (source is None or (result, SH.sourceShape, source) in report)
            for result in report.subjects(SH.focusNode, focus)
        ), details)

    def test_training_case_and_coverage(self):
        self.check()
        classes = set(self.ontology.subjects(RDF.type, OWL.Class))
        for cls in classes:
            if str(cls).startswith(str(MC)):
                self.assertIn(cls, self.shapes.objects(None, SH.targetClass))
                self.assertIn(cls, self.data.objects(None, RDF.type))
        for kind in [OWL.ObjectProperty, OWL.DatatypeProperty]:
            for prop in self.ontology.subjects(RDF.type, kind):
                self.assertIn(prop, self.shapes.objects(None, SH.path))

    def test_combined_profiles(self):
        # Unrelated enterprise/production shapes once required extra start
        # times on every CAC event once the subclass hierarchy was visible.
        shapes, ontology = Graph(), Graph()
        for module in ["missing-child", "core-spine", "core", "synthesis",
                       "physical-evidence", "extremist-enterprises", "production"]:
            base = ROOT / "ontology" / f"cacontology-{module}"
            shapes.parse(f"{base}-shapes.ttl")
            ontology.parse(f"{base}.ttl")
        conforms, _, details = validate(self.data, shacl_graph=shapes, ont_graph=ontology)
        self.assertTrue(conforms, details)

    def test_vehicle_does_not_imply_suspicion(self):
        graph = Graph().parse(ROOT / "ontology/cacontology-physical-evidence.ttl")
        self.assertIn((PHYSICAL.SuspectVehicle, RDFS.subClassOf, PHYSICAL.Vehicle), graph)
        for field in ["Make", "Model", "Year", "Color", "LicensePlate", "VIN"]:
            self.assertEqual(set(graph.objects(PHYSICAL["vehicle" + field], RDFS.domain)),
                             {PHYSICAL.Vehicle})

        self.data.set((EX.vehicle, PHYSICAL.vehicleYear, Literal("2016")))
        self.check(EX.vehicle)

    def test_local_times_require_an_offset(self):
        self.data.set((EX.report, MC.discoveredMissingTime,
                       Literal("2026-09-01T15:40:00", datatype=XSD.dateTimeStamp)))
        self.check(EX.report)

    def test_required_fields(self):
        pairs = [
            (EX.sighting, CORE.startTime), (EX.report, MC.missingChild),
            (EX.initial, MC.missingChildCaseType), (EX.entry, MC.ncicMissingPersonCategory),
            (EX.evaluation, MC.alternativeAction), (EX.evaluation, ACTION.performer),
            (EX.cancel, MC.updatesAlert), (EX.notification, MC.notifiedOrganization),
            (EX.lead, MC.leadDisposition), (EX.lead, MC.closedBy),
            (EX.lead, MC.dispositionRationale), (EX.search, MC.searchOutcome),
            (EX.stop, MC.contactOutcome), (EX.video, MC.videoReviewStatus),
        ]
        for subject, predicate in pairs:
            with self.subTest(subject=subject, predicate=predicate):
                old = list(self.data.triples((subject, predicate, None)))
                self.data.remove((subject, predicate, None))
                self.check(subject)
                for triple in old:
                    self.data.add(triple)

    def test_ncic_boundary_uses_receipt_time(self):
        self.data.set((EX.entry, ACTION.startTime, Literal("2026-09-01T22:18:00Z", datatype=XSD.dateTime)))
        self.check()
        self.data.set((EX.entry, ACTION.startTime, Literal("2026-09-01T22:18:01Z", datatype=XSD.dateTime)))
        self.check(EX.entry, SH.Warning, MCS.LateEntryShape)
        self.data.set((EX.entry, MC.ncicFile, Literal("wanted_person")))
        self.data.remove((EX.entry, MC.ncicMissingPersonCategory, None))
        self.check()

    def test_local_criterion_warns_and_unknown_is_distinct_from_unmet(self):
        self.data.set((EX.age, MC.alertCriterion, Literal("local_plan_item")))
        self.check(EX.age, SH.Warning)
        self.data.add((EX.belief, MC.criterionStatus, Literal("not_met")))
        self.check(EX.belief)

    def test_alert_history_cycle(self):
        self.data.set((EX.update, MC.updatesAlert, EX.cancel))
        self.check(EX.update, source=MCS.PublicAlertActionShape)

    def test_lead_number_scope_and_assignment(self):
        self.data.add((EX.other, RDF.type, CASE.Investigation))
        self.data.add((EX.other, CORE.object, EX.second))
        self.data.add((EX.second, RDF.type, MC.InvestigativeLead))
        self.data.add((EX.second, MC.leadNumber, Literal("0042")))
        self.data.add((EX.second, MC.leadPriority, Literal("routine")))
        self.check()
        self.data.add((EX.case, CORE.object, EX.second))
        self.check(EX.second, source=MCS.InvestigativeLeadShape)
        self.data.set((EX.second, MC.leadNumber, Literal("0043")))
        self.data.add((EX.lead, ACTION.performer, EX.supervisor))
        self.check(EX.lead)

    def test_search_outcomes_and_probabilities(self):
        self.data.add((EX.search, MC.foundClue, EX.item))
        self.check(EX.search, source=MCS.SegmentSearchActionShape)
        self.data.set((EX.search, MC.searchOutcome, Literal("clue_found")))
        self.check()
        self.data.remove((EX.search, MC.foundClue, None))
        self.check(EX.search)
        self.data.set((EX.search, MC.searchOutcome, Literal("incomplete")))
        for value in ["0.0", "1.0", "-0.1", "1.1"]:
            with self.subTest(value=value):
                self.data.set((EX.search, MC.probabilityOfDetection, Literal(value, datatype=XSD.decimal)))
                self.check(None if value in ("0.0", "1.0") else EX.search)

    def test_canvass_followup_must_be_later(self):
        self.data.set((EX.again, ACTION.startTime, Literal("2026-09-01T17:10:00-04:00", datatype=XSD.dateTime)))
        self.check(EX.door, SH.Warning, MCS.UnscheduledRevisitShape)
        self.data.set((EX.door, MC.revisitRequired, Literal(True)))
        self.check()

    def query(self, name):
        path = ROOT / "example_SPARQL_queries" / f"missing-child-{name}.rq"
        return list(self.data.query(path.read_text(encoding="utf-8")))

    def test_retention_window(self):
        self.data.set((EX.video, MC.videoReviewStatus, Literal("not_retrieved")))
        for hours in (-1, 25, 12):
            deadline = datetime.now(timezone.utc) + timedelta(hours=hours)
            self.data.set((EX.video, MC.videoRetentionDeadline,
                           Literal(deadline.isoformat(), datatype=XSD.dateTimeStamp)))
            self.assertEqual(len(self.query("video")), 1 if hours == 12 else 0)
            self.check(EX.video if hours == 12 else None, SH.Warning, MCS.RetentionRiskShape)

    def test_competency_queries(self):
        self.assertEqual(self.query("timeline")[0].officer, EX.officer)
        self.assertEqual(self.query("alerts")[0].alternative, EX.advisory)
        self.assertEqual(str(self.query("search")[0].outcome), "nothing_found")
        self.assertEqual(self.query("leads"), [])
        self.data.set((EX.lead, ACTION.actionStatus, Literal("Pending")))
        self.assertEqual(self.query("leads")[0].investigator, EX.officer)


if __name__ == "__main__":
    unittest.main()
