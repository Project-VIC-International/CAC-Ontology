"""Cross-module fixtures for #62, #63 and #74. All data are fictional."""
from pathlib import Path
import unittest

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, SH, URIRef, XSD


ONTOLOGY = Path(__file__).resolve().parents[1] / "ontology"
CORE = Namespace("https://cacontology.projectvic.org/core#")
LEGAL = Namespace("https://cacontology.projectvic.org/legal-harmonization#")
GUFO = Namespace("http://purl.org/nemo/gufo#")
ACTION = Namespace("https://ontology.unifiedcyberontology.org/uco/action/")
NAME = URIRef("https://ontology.unifiedcyberontology.org/uco/core/name")
EX = Namespace("urn:cac:test:")
PREFIXES = """
    @prefix ex: <urn:cac:test:> .
    @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
    @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
    @prefix gufo: <http://purl.org/nemo/gufo#> .
    @prefix core: <https://cacontology.projectvic.org/core#> .
    @prefix cac: <https://cacontology.projectvic.org#> .
    @prefix legal: <https://cacontology.projectvic.org/legal-harmonization#> .
    @prefix grooming: <https://cacontology.projectvic.org/grooming#> .
    @prefix coord: <https://cacontology.projectvic.org/investigation-coordination#> .
    @prefix identity: <https://ontology.unifiedcyberontology.org/uco/identity/> .
    @prefix action: <https://ontology.unifiedcyberontology.org/uco/action/> .
    @prefix investigation: <https://ontology.caseontology.org/case/investigation/> .
"""


class CrossModuleShapes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shapes = Graph()
        for path in sorted(ONTOLOGY.glob("*-shapes.ttl")):
            cls.shapes.parse(path)

    def check(self, graph, expected=True):
        ok, report, detail = validate(graph, shacl_graph=self.shapes, inference="none", advanced=True)
        self.assertIsInstance(report, Graph, detail)
        self.assertEqual(ok, expected, detail)
        return report

    def test_role_phase_and_statute_instances(self):
        data = Graph().parse(data=PREFIXES + """
            ex:role a cac:OffenderRole, core:Role ; rdfs:label "example role"@en ;
                cac:hasRoleBeginPoint "2026-01-01T00:00:00Z"^^xsd:dateTimeStamp .
            ex:phase a grooming:GroomingPhase, core:Phase ; rdfs:label "phase"@fr .
            ex:legislator a legal:LegislativeRole, core:Role ; rdfs:label "legislator" .
            ex:act a legal:Statute .
        """, format="turtle")
        data.add((EX.act, NAME, Literal("Example Act 2000, section 1")))
        self.check(data)
        data.remove((EX.act, NAME, None))
        report = self.check(data, False)
        self.assertIn(NAME, report.objects(None, SH.resultPath))
        self.assertNotIn(RDFS.subClassOf, report.objects(None, SH.resultPath))

    def test_minimal_role_without_class_axioms(self):
        data = Graph().parse(data=PREFIXES + """
            ex:role a cac:OffenderRole, core:Role ; rdfs:label "example role"@en .
        """, format="turtle")
        for module in ("grooming", "forensics", "investigation-coordination", "core-spine"):
            with self.subTest(module=module):
                shapes = Graph().parse(ONTOLOGY / f"cacontology-{module}-shapes.ttl")
                ok, _, detail = validate(data, shacl_graph=shapes)
                self.assertTrue(ok, detail)

    def test_declaration_level_alignment(self):
        graph = Graph().parse(ONTOLOGY / "cacontology-legal-harmonization.ttl")
        self.assertIn((LEGAL.Statute, RDFS.subClassOf, LEGAL.LegislativeInstrument), graph)
        self.assertIn((LEGAL.LegislativeRole, RDFS.subClassOf, CORE.Role), graph)
        data = Graph().parse(data=PREFIXES + """
            ex:bad a gufo:Kind ; rdfs:subClassOf ex:intermediate .
            ex:intermediate rdfs:subClassOf core:Role .
        """, format="turtle")
        report = self.check(data, False)
        self.assertIn(CORE.Role, report.objects(None, SH.value))

    def test_kind_is_checked_on_the_class_only(self):
        data = Graph().parse(data=PREFIXES + """
            ex:law a legal:AgeVerificationLaw .
        """, format="turtle")
        self.check(data)
        data.add((LEGAL.AgeVerificationLaw, RDF.type, OWL.Class))
        self.assertIn(LEGAL.AgeVerificationLaw, self.check(data, False).objects(None, SH.focusNode))
        data.add((LEGAL.AgeVerificationLaw, RDF.type, GUFO.Kind))
        shapes = Graph().parse(ONTOLOGY / "cacontology-legal-harmonization-shapes.ttl")
        ok, _, detail = validate(data, shacl_graph=shapes)
        self.assertTrue(ok, detail)

    def test_agency_sharing_event(self):
        data = Graph().parse(data=PREFIXES + """
            ex:a a identity:Organization .
            ex:b a identity:Organization .
            ex:share a coord:InformationSharing, core:Event ;
                rdfs:label "coordination"@fr ;
                coord:sharingType "case_information" ;
                coord:classificationLevel "unclassified" ;
                coord:sharingMechanism "secure_email" ;
                coord:reciprocity true ;
                coord:sharingAgreement true ;
                coord:sharesFromAgency ex:a ;
                coord:sharesWithAgency ex:b ;
                gufo:hasBeginPointInXSDDateTimeStamp "2026-01-01T00:00:00Z"^^xsd:dateTimeStamp .
        """, format="turtle")
        self.check(data)
        start = GUFO.hasBeginPointInXSDDateTimeStamp
        data.set((EX.share, start, Literal("2026-01-01T00:00:00Z", datatype=XSD.dateTime)))
        self.assertIn(start, self.check(data, False).objects(None, SH.resultPath))
        data.remove((EX.share, start, None))
        data.set((EX.share, RDFS.label, Literal(42)))
        self.assertIn(RDFS.label, self.check(data, False).objects(None, SH.resultPath))

    def test_report_classification_on_report_only(self):
        hotline = Namespace("https://cacontology.projectvic.org/hotlines#")
        data = Graph()
        data.add((EX.review, RDF.type, hotline.ReportReviewAction))
        data.add((EX.review, ACTION.performer, EX.analyst))
        data.add((EX.report, hotline.triggersAction, EX.review))
        data.add((EX.review, hotline.classification, EX.classification))
        report = self.check(data, False)
        self.assertIn(EX.review, report.objects(None, SH.focusNode))
        data.remove((EX.review, hotline.classification, EX.classification))
        data.add((EX.report, hotline.classification, EX.classification))
        self.check(data)

    def test_action_scope(self):
        data = Graph().parse(data=PREFIXES + """
            action:ActionLifecycle rdfs:subClassOf action:Action .
            ex:lifecycle a action:ActionLifecycle .
            ex:ordinary a action:Action ; action:performer ex:person .
        """, format="turtle")
        self.check(data)
        data.parse(data=PREFIXES + """
            ex:investigate a investigation:InvestigativeAction ;
                action:startTime "2026-01-01T00:00:00Z"^^xsd:dateTime .
        """, format="turtle")
        report = self.check(data, False)
        self.assertEqual(set(report.objects(None, SH.focusNode)), {EX.investigate})
        self.assertEqual(set(report.objects(None, SH.resultPath)), {ACTION.object, ACTION.performer})
        data.add((EX.investigate, ACTION.object, EX.item))
        data.add((EX.investigate, ACTION.performer, EX.person))
        self.check(data)

    def test_shared_datatypes_consistent(self):
        for prop in (GUFO.hasBeginPointInXSDDateTimeStamp, GUFO.hasEndPointInXSDDateTimeStamp):
            constraints = set(self.shapes.subjects(SH.path, prop))
            self.assertTrue(constraints)
            for shape in constraints:
                for dtype in self.shapes.objects(shape, SH.datatype):
                    self.assertEqual(dtype, XSD.dateTimeStamp, shape)
        for shape in self.shapes.subjects(SH.path, RDFS.label):
            self.assertNotEqual(self.shapes.value(shape, SH.datatype), XSD.string, shape)


if __name__ == "__main__":
    unittest.main()
