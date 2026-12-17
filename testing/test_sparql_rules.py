"""SHACL-AF runtime checks. Query coverage lives in test_all_shapes_sparql_syntax."""
from pathlib import Path
import unittest

from pyshacl import shacl_rules
from rdflib import Dataset, Graph, Literal, Namespace, RDF, URIRef, XSD

ONTOLOGY = Path(__file__).resolve().parents[1] / "ontology"
BASE = "https://cacontology.projectvic.org/"
HOTLINE = Namespace(BASE + "hotlines#")
FINDING = URIRef(BASE + "core#validationFinding")
SUBJECT = URIRef("urn:cac:example:subject")


class SparqlRuleConstructTest(unittest.TestCase):
    def findings(self, module, data):
        shapes = Graph().parse(ONTOLOGY / f"cacontology-{module}-shapes.ttl")
        before = set(data)
        derived = shacl_rules(data, shacl_graph=shapes, inplace=False, iterate_rules=True)
        self.assertEqual(before, set(data))
        # pySHACL 0.40 returns a Dataset. Check the union of all its contexts
        # so that a derived triple in a named graph cannot evade the test.
        triples = ({(s, p, o) for s, p, o, _ in derived.quads()}
                   if isinstance(derived, Dataset) else set(derived))
        self.assertTrue(before <= triples)
        self.assertTrue(all(predicate == FINDING for _, predicate, _ in triples - before))
        return {str(o) for s, p, o in triples if s == SUBJECT and p == FINDING}

    def test_hotline_missing_and_present_capability(self):
        data = Graph()
        data.add((SUBJECT, RDF.type, HOTLINE.HotlineOrganization))
        self.assertEqual(self.findings("hotlines", data), {"hotlines.OrganizationalError"})
        data.add((SUBJECT, HOTLINE.hasCapability, Literal("Multilingual intake")))
        self.assertFalse(self.findings("hotlines", data))

    def test_cardinality_checks_include_zero(self):
        for module, cls, prop, code in (
            ("asset-forfeiture", "MultiStateForfeiture", "involvesJurisdiction", "JurisdictionalError"),
            ("hotlines", "MultiAgencyCoordination", "hasParticipant", "CoordinationParticipantError"),
        ):
            ns = Namespace(BASE + module + "#")
            data = Graph()
            data.add((SUBJECT, RDF.type, ns[cls]))
            for count in range(3):
                with self.subTest(module=module, participants=count):
                    if count:
                        data.add((SUBJECT, ns[prop], URIRef(f"urn:agency:{count}")))
                    self.assertEqual(self.findings(module, data), {f"{module}.{code}"} if count < 2 else set())

    def test_anchored_temporal_and_count_rules(self):
        for module, cls, prop, value, code in (
            ("athletic-exploitation", "DualCoachingRoleExploitation", "multipleRoles",
             Literal(1, datatype=XSD.nonNegativeInteger), "DualRoleValidationError"),
            ("ai-csam", "AIGeneratedCSAM", "artificialnessLevel",
             Literal("unknown"), "GenerationProcessError"),
        ):
            ns = Namespace(BASE + module.removesuffix("-exploitation") + "#")
            data = Graph()
            data.add((SUBJECT, RDF.type, ns[cls]))
            data.add((SUBJECT, ns[prop], value))
            self.assertIn(f"{module}.{code}", self.findings(module, data))
        data = Graph()
        data.add((SUBJECT, RDF.type, URIRef(BASE + "case-management#CaseWorkflow")))
        start = URIRef(BASE + "gufo#workflowBeginTime")
        end = URIRef(BASE + "gufo#workflowEndTime")
        data.add((SUBJECT, start, Literal("2026-01-02T00:00:00Z", datatype=XSD.dateTime)))
        data.add((SUBJECT, end, Literal("2026-01-01T00:00:00Z", datatype=XSD.dateTime)))
        self.assertIn("case-management.TemporalInconsistencyError", self.findings("case-management", data))


if __name__ == "__main__":
    unittest.main()
