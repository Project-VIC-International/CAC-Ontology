"""Source-stated gender on people, independent of role or registration (#76)."""

from pathlib import Path
import unittest

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[1]
CAC = Namespace("https://cacontology.projectvic.org#")
PERSON = Namespace("https://ontology.unifiedcyberontology.org/uco/identity/").Person
EX = Namespace("https://example.org/safeguarding/")


class TestPersonGender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shapes = Graph().parse(ROOT / "ontology/cacontology-core-shapes.ttl")

    def setUp(self):
        self.graph = Graph().parse(ROOT / "examples_knowledge_graphs/person-gender-example.ttl")

    def check(self, component=None):
        valid, report, messages = validate(self.graph, shacl_graph=self.shapes, inference="none")
        self.assertEqual(valid, component is None, messages)
        if component:
            expected = set(self.shapes.objects(CAC.PersonGenderShape, SH.property))
            expected.add(CAC.PersonGenderShape)
            self.assertTrue(any(
                report.value(result, SH.sourceShape) in expected
                and report.value(result, SH.focusNode) == EX["person-1"]
                for result in report.subjects(SH.sourceConstraintComponent, component)
            ), messages)

    def test_role_bearers(self):
        self.check()
        rows = self.graph.query("""
            PREFIX cac: <https://cacontology.projectvic.org#>
            SELECT ?roleType ?gender WHERE {
                ?person cac:playsRole ?role ; cac:gender ?gender .
                ?role a ?roleType .
            }
        """)
        self.assertEqual(set(rows), {
            (CAC.VictimRole, Literal("Female")), (CAC.OffenderRole, Literal("Male")),
        })

    def test_unknown_and_absent_are_both_permitted(self):
        self.graph.set((EX["person-1"], CAC.gender, Literal("Unknown")))
        self.graph.remove((EX["person-2"], CAC.gender, None))
        self.check()

    def test_invalid_value(self):
        self.graph.set((EX["person-1"], CAC.gender, Literal("unstated")))
        self.check(SH.InConstraintComponent)

    def test_multiple_values(self):
        self.graph.add((EX["person-1"], CAC.gender, Literal("Male")))
        self.check(SH.MaxCountConstraintComponent)

    def test_subject_must_be_person(self):
        self.graph.remove((EX["person-1"], RDF.type, PERSON))
        self.check(SH.ClassConstraintComponent)


if __name__ == "__main__":
    unittest.main()
