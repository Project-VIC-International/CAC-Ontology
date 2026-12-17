"""Regression tests for claims, quotation integrity and review (#52–55)."""
from pathlib import Path
import unittest

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, OWL, RDF, URIRef
from rdflib.namespace import SH

if __package__:
    from .upstream import fetch_upstream
else:
    from upstream import fetch_upstream

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "examples_knowledge_graphs/analytic-claims.ttl"
BASE = "https://cacontology.projectvic.org/"
CLAIM = Namespace(BASE + "claims#")
COMM = Namespace(BASE + "communications#")
DET = Namespace(BASE + "detection#")
SYN = Namespace(BASE + "synthesis#")
ACTION = Namespace("https://ontology.unifiedcyberontology.org/uco/action/")
CORE = Namespace("https://ontology.unifiedcyberontology.org/uco/core/")
TYPES = Namespace("https://ontology.unifiedcyberontology.org/uco/types/")


def module(name):
    return ROOT / f"ontology/cacontology-{name}.ttl"


class TestAnalyticClaims(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = Graph().parse(FIXTURE)
        cls.shapes, cls.ontology = Graph(), Graph()
        for name in ("core-spine", "detection", "claims", "communications", "synthesis"):
            cls.shapes.parse(module(name + "-shapes"))
            cls.ontology.parse(module(name))

    def test_graph_and_class_references(self):
        jsonld = Graph().parse(FIXTURE.with_suffix(".jsonld"), format="json-ld")
        self.assertEqual(set(jsonld), set(self.data))
        declarations = Graph().parse(module("grooming")).parse(module("sextortion"))
        for concept in self.data.objects(None, COMM.signalsConcept):
            self.assertIn((concept, RDF.type, OWL.Class), declarations)
        for ontology in (None, self.ontology):
            conforms, _, details = validate(self.data, shacl_graph=self.shapes,
                                            ont_graph=ontology, inference="none")
            self.assertTrue(conforms, details)

    def test_pinned_case_uco(self):
        # Validate against actual upstream shape definitions, including Info results.
        foundation = Graph()
        for path in fetch_upstream():
            if path.stem != "gufo":
                foundation.parse(path)
        conforms, _, details = validate(self.data, shacl_graph=foundation,
                                        ont_graph=foundation + self.ontology, inference="none")
        self.assertTrue(conforms, details)

    def test_missing_and_unrelated_scheme_members(self):
        shapes = Graph().parse(module("detection-shapes"))
        for data in (Graph(), Graph().parse(module("detection"))):
            conforms, _, details = validate(data, shacl_graph=shapes)
            self.assertTrue(conforms, details)
        for name in ("SAR", "COPINE"):
            data = Graph().parse(module("detection"))
            scheme = DET[name + "ClassificationScheme"]
            data.remove((DET[name.lower() + "-1"], None, None))
            conforms, report, details = validate(data, shacl_graph=shapes)
            self.assertFalse(conforms, details)
            self.assertIn(scheme, report.objects(None, SH.focusNode))

    def reject(self, focus, triple, *, remove=False, shape=None):
        data = Graph() + self.data
        if remove:
            self.assertTrue(any(data.triples(triple)))
            data.remove(triple)
        else:
            data.add(triple)
        conforms, report, details = validate(data, shacl_graph=self.shapes, inference="none",
                                            focus_nodes=[str(focus)])
        self.assertFalse(conforms, details)
        self.assertTrue(any(
            (result, SH.resultSeverity, SH.Violation) in report
            and (shape is None or (result, SH.sourceShape, shape) in report)
            for result in report.subjects(SH.focusNode, focus)
        ), details)

    def test_detector_cannot_be_recovered_generator(self):
        tool = self.data.value(predicate=CLAIM.detectorModelID, object=Literal("test-detector"))
        recovered = self.data.value(predicate=RDF.type, object=CLAIM.RecoveredGeneratorArtifact)
        recovery = self.data.value(predicate=CLAIM.recoveredGenerator, object=recovered)
        shape = URIRef(BASE + "claims/shapes#GeneratorIdentityShape")
        self.reject(tool, (recovery, CLAIM.recoveredGenerator, tool), shape=shape)
        self.reject(recovered, (tool, OWL.sameAs, recovered), shape=shape)
        self.reject(recovered, (recovered, CLAIM.detectorModelID, Literal("misplaced")))
        self.reject(tool, (tool, CLAIM.detectorModelSHA256, Literal("truncated")))

    def test_claim_constraints(self):
        claim = self.data.value(predicate=CORE.statement, object=Literal("The landscape contains synthetic pixels."))
        self.reject(claim, (claim, CLAIM.generatorCandidate, Literal("unsupported inference")))
        self.reject(claim, (claim, CLAIM.claimState, Literal("failed")))
        self.reject(claim, (claim, CLAIM.supportingEvidence, None), remove=True)
        self.reject(claim, (None, CORE.object, claim), remove=True)
        self.reject(claim, (claim, CLAIM.contradictingEvidence, claim))
        event = self.data.value(predicate=RDF.type, object=CLAIM.ExaminerReconstructionAction)
        self.reject(event, (event, ACTION.environment, None), remove=True)

    def test_quote_integrity_and_review(self):
        quote = self.data.value(predicate=SYN.exactQuote, object=Literal("draft"))
        self.reject(quote, (quote, COMM.characterEnd, None), remove=True)
        self.reject(quote, (quote, SYN.exactQuote, None), remove=True)
        corrupted = Graph() + self.data
        corrupted.set((quote, COMM.characterStart, Literal(8)))
        corrupted.set((quote, COMM.characterEnd, Literal(13)))
        digest = next(corrupted.subjects(RDF.type, TYPES.Hash))
        corrupted.set((digest, TYPES.hashValue, Literal("00")))
        conforms, report, details = validate(corrupted, shacl_graph=self.shapes, inference="none")
        self.assertFalse(conforms, details)
        self.assertIn(quote, report.objects(None, SH.focusNode))
        messages = [str(m) for m in report.objects(None, SH.resultMessage)]
        self.assertTrue(any("verbatim SHA-256" in m for m in messages), details)
        self.assertTrue(any("offsets differ" in m for m in messages), details)
        review = self.data.value(predicate=DET.reviewDecision, object=Literal("rejected"))
        self.reject(review, (review, DET.falsePositiveReason, None), remove=True)
        result = self.data.value(predicate=RDF.type, object=COMM.CommunicationDetectionResult)
        self.reject(result, (review, DET.reviewedBy, None), remove=True)
        run = self.data.value(predicate=RDF.type, object=DET.AutomatedDetectionAction)
        detector = self.data.value(run, ACTION.instrument)
        self.reject(run, (run, DET.confidenceScore, self.data.value(result, DET.confidenceScore)))
        self.reject(detector, (detector, DET.detectionThreshold, self.data.value(run, DET.detectionThreshold)))
        trade = self.data.value(predicate=RDF.type, object=COMM.CSAMTradeSolicitationMessage)
        self.reject(trade, (trade, COMM.tradeDirection, Literal("unknown")))
        entry = self.data.value(predicate=RDF.type, object=COMM.CodedLanguageLexiconEntry)
        self.reject(entry, (entry, COMM.lexiconReviewer, None), remove=True)

    def rows(self, query):
        path = ROOT / f"example_SPARQL_queries/{query}.rq"
        return list(self.data.query(path.read_text(encoding="utf-8")))

    def test_media_competency_questions(self):
        rows = self.rows("analytic-claims")

        def result(kind, state):
            matches = [row for row in rows if str(row.kind) == kind and str(row.state) == state]
            self.assertTrue(matches, (kind, state))
            return matches[0]

        model = result("artifact_recovery", "supported")
        self.assertIsNotNone(model.artifact)
        self.assertEqual(model.item, result("historical_execution", "not_supported").item)
        self.assertEqual(model.item, result("capability", "inconclusive").item)
        execution = result("historical_execution", "supported")
        self.assertIsNone(execution.actor)
        self.assertIsNone(execution.artifact)
        self.assertIn((execution.support, CORE.name, Literal("Remote service job log")), self.data)
        self.assertEqual(str(result("generator_hypothesis", "inconclusive").candidate), "Service B")
        self.assertTrue(any(str(row.basis) == "session" and row.actor for row in rows))
        self.assertIsNone(result("intent_context", "not_examined").support)
        lineage = result("derivation", "supported")
        self.assertEqual(lineage.item, execution.item)
        self.assertNotEqual(lineage.item, lineage.source)
        experiment = result("reconstruction", "supported")
        self.assertEqual(experiment.input, lineage.source)
        self.assertIsNotNone(experiment.environment)
        self.assertIsNotNone(experiment.output)
        self.assertNotEqual(experiment.output, lineage.item)
        conflict = result("media_assessment", "inconclusive")
        self.assertTrue(conflict.support and conflict.contradiction)
        assessment = result("media_assessment", "supported")
        self.assertEqual(str(assessment.detectorID), "test-detector")
        self.assertEqual(assessment.item, conflict.item)
        self.assertNotEqual(assessment.run, conflict.run)

    def test_communication_competency_questions(self):
        finding, = self.rows("communication-findings")
        self.assertEqual(str(finding.concept), BASE + "sextortion#ImageLeakThreat")
        self.assertEqual(str(finding.quote), "Send the draft")
        self.assertTrue(finding.reviewer and finding.reason)
        self.assertEqual(str(finding.decision), "rejected")
        self.assertEqual(str(finding.tier), "medium")
        self.assertGreater(finding.score, finding.threshold)
        readings = {str(row.term): row for row in self.rows("coded-language")}
        self.assertEqual(readings["draft"].message, finding.message)
        self.assertIsNone(readings["draft"].entry)
        self.assertTrue(readings["draft"].instrument)
        reviewed = readings["🚦"]
        self.assertTrue(reviewed.entry and reviewed.version and reviewed.concept)
        self.assertEqual(str(reviewed.benign), "Traffic signal")
        self.assertEqual(str(reviewed.meaning), "Wait for permission")
        trade = self.rows("trade-solicitations")
        self.assertEqual({row.link for row in trade}, {COMM.attachedFile, COMM.referencedFile})
        self.assertEqual(len({row.file for row in trade}), 2)
        self.assertTrue(all(row.sender and row.recipient and str(row.direction) == "request" for row in trade))
