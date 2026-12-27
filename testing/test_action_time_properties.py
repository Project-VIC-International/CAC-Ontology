"""Regression coverage for action and event time properties in issue #86."""
from pathlib import Path
import unittest

from pyshacl import validate
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import RDF, RDFS, SH, XSD

from upstream import fetch_upstream

ROOT = Path(__file__).resolve().parents[1]
ACTION = Namespace("https://ontology.unifiedcyberontology.org/uco/action/")
CORE = Namespace("https://ontology.unifiedcyberontology.org/uco/core/")
FORENSICS = Namespace("https://cacontology.projectvic.org/forensics#")
INFRA = Namespace("https://cacontology.projectvic.org/infrastructure#")
PLATFORMS = Namespace("https://cacontology.projectvic.org/platforms#")
PRODUCTION = Namespace("https://cacontology.projectvic.org/production#")
SEXTORTION = Namespace("https://cacontology.projectvic.org/sextortion#")
TACTICAL = Namespace("https://cacontology.projectvic.org/tactical#")
UNDERCOVER = Namespace("https://cacontology.projectvic.org/undercover#")
EX = Namespace("urn:example:action-times:")

START = Literal("2026-01-05T10:00:00Z", datatype=XSD.dateTime)
END = Literal("2026-01-05T09:00:00Z", datatype=XSD.dateTime)


class TestActionTimeProperties(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = Graph()
        for path in sorted((ROOT / "ontology").glob("*.ttl")):
            cls.ontology.parse(path)
        for path in fetch_upstream():
            cls.ontology.parse(path)

        cls.shapes = Graph()
        for path in sorted((ROOT / "ontology").glob("*-shapes.ttl")):
            cls.shapes.parse(path)

    def assert_time_shape_reports(self, shape, data, message=None, shapes=None):
        conforms, report, details = validate(
            data, shacl_graph=shapes or self.shapes, inference="none", abort_on_first=False
        )
        self.assertFalse(conforms, details)
        results = [
            result for result in report.subjects(SH.sourceShape, shape)
            if report.value(result, SH.resultSeverity) == SH.Violation
        ]
        self.assertTrue(results, f"{shape} did not report a violation: {details}")
        if message:
            self.assertIn(message, {str(report.value(r, SH.resultMessage)) for r in results})
        return report

    def test_action_shapes_do_not_use_core_start_or_end_time(self):
        action_time_iris = {CORE.startTime, CORE.endTime}
        audited = set()
        for shape in self.shapes.subjects(RDF.type, SH.NodeShape):
            targets = set(self.shapes.objects(shape, SH.targetClass))
            action_targets = {
                target for target in targets
                if target == ACTION.Action
                or ACTION.Action in self.ontology.transitive_objects(target, RDFS.subClassOf)
            }
            if not action_targets:
                continue
            audited.update(action_targets)
            for prop_shape in self.shapes.objects(shape, SH.property):
                path = self.shapes.value(prop_shape, SH.path)
                self.assertNotIn(
                    path, action_time_iris,
                    f"{shape} targets an action class and uses {path}",
                )
            for constraint in self.shapes.objects(shape, SH.sparql):
                for predicate in (SH.select, SH.ask, SH.construct):
                    query = self.shapes.value(constraint, predicate)
                    if query:
                        self.assertNotRegex(
                            str(query), r"uco-core:(?:startTime|endTime)\b",
                            f"{shape} targets an action class and queries core time",
                        )
        self.assertTrue(audited, "No UCO Action subclasses were found in loaded ontologies")

    def test_each_action_time_constraint_reports_bad_times(self):
        cases = [
            (FORENSICS.TemporalValidationShape, FORENSICS.ForensicAcquisitionAction, "reverse"),
            (FORENSICS.VerificationTimingShape, FORENSICS.EvidenceVerificationAction, "verification"),
            (INFRA.TemporalValidationShape, INFRA.InfrastructureTakedown, "reverse"),
            (INFRA.TakedownSequenceValidationShape, INFRA.InfrastructureAnalysis, "sequence"),
            (PLATFORMS.TemporalActionValidationShape, PLATFORMS.DataPreservationAction, "reverse"),
            (PRODUCTION.TemporalValidationShape, PRODUCTION.ProductionOffense, "reverse"),
            (SEXTORTION.TemporalValidationShape, SEXTORTION.SextortionIncident, "reverse"),
            (TACTICAL.TemporalValidationShape, TACTICAL.TacticalOperation, "reverse"),
            (UNDERCOVER.TemporalValidationShape, UNDERCOVER.UndercoverOperation, "reverse"),
        ]
        for index, (shape, target, mode) in enumerate(cases):
            with self.subTest(shape=shape):
                data = Graph()
                subject = EX[f"action-{index}"]
                data.add((subject, RDF.type, target))
                if mode == "reverse":
                    data.add((subject, ACTION.startTime, START))
                    data.add((subject, ACTION.endTime, END))
                    expected = "Start time must be before end time when both are specified."
                    if shape == FORENSICS.TemporalValidationShape:
                        expected = "Acquisition start time must be before end time when both are specified."
                    elif shape == TACTICAL.TemporalValidationShape:
                        expected = "Operation start time must be before end time when both are specified."
                    report = self.assert_time_shape_reports(shape, data, expected)
                    if shape == PLATFORMS.TemporalActionValidationShape:
                        messages = [str(report.value(r, SH.resultMessage))
                                    for r in report.subjects(SH.resultSeverity, SH.Violation)]
                        self.assertEqual(messages, [expected])
                elif mode == "verification":
                    acquisition, image, digest = EX.acquisition, EX.image, EX.digest
                    data.add((acquisition, RDF.type, FORENSICS.ForensicAcquisitionAction))
                    data.add((acquisition, FORENSICS.forensicCopy, image))
                    data.add((image, FORENSICS.verificationHash, digest))
                    data.add((subject, ACTION.object, digest))
                    data.add((subject, ACTION.startTime, END))
                    data.add((acquisition, ACTION.startTime, START))
                    self.assert_time_shape_reports(
                        shape, data, "Evidence verification should occur after acquisition."
                    )
                else:
                    infrastructure, takedown = EX.infrastructure, EX.takedown
                    data.add((subject, INFRA.analysesInfrastructure, infrastructure))
                    data.add((takedown, INFRA.targetsInfrastructure, infrastructure))
                    data.add((subject, ACTION.startTime, END))
                    data.add((takedown, ACTION.startTime, START))
                    self.assert_time_shape_reports(
                        shape, data,
                        "Infrastructure analysis should occur after takedown operations when analyzing seized infrastructure.",
                    )

    def test_platform_event_shapes_keep_core_time_validation(self):
        shapes = Graph().parse(ROOT / "ontology/cacontology-platforms-shapes.ttl")
        shape = PLATFORMS.TemporalValidationShape
        for target in (PLATFORMS.ContentModerationAction, PLATFORMS.AccountSuspensionAction):
            with self.subTest(target=target):
                data = Graph()
                data.add((EX.event, RDF.type, target))
                data.add((EX.event, CORE.startTime, START))
                data.add((EX.event, CORE.endTime, END))
                self.assert_time_shape_reports(
                    shape, data,
                    "Start time must be before end time when both are specified.", shapes,
                )

    def test_police1_query_returns_its_emergency_disclosure_request(self):
        data = Graph().parse(
            ROOT / "examples_knowledge_graphs/police1-modern-missing-child-investigations-2026-example.ttl"
        )
        query_text = (ROOT / "example_SPARQL_queries/police1-modern-missing-child-investigations-2026-analytics.rq").read_text()
        prefixes = "\n".join(line for line in query_text.splitlines() if line.startswith("PREFIX "))
        section = query_text.split("# Q3:", 1)[1].split("# Q4:", 1)[0]
        query = section[section.index("SELECT"): ]
        self.assertEqual(len(list(data.query(prefixes + "\n" + query))), 1)


if __name__ == "__main__":
    unittest.main()
