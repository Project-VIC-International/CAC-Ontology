"""Reject data that parses but violates the published property's value contract."""
import hashlib
import unittest

from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef, XSD

from check_undefined_terms import ROOT, data_graph, tracked
from upstream import fetch_upstream

EXAMPLES = ROOT / "examples_knowledge_graphs"
UCO = "https://ontology.unifiedcyberontology.org/uco/"
TYPES = Namespace(UCO + "types/")
OBSERVABLE = Namespace(UCO + "observable/")
IDENTITY = Namespace(UCO + "identity/")
CORE = Namespace(UCO + "core/")
CAC = Namespace("https://cacontology.projectvic.org#")
TRAFFICKING = Namespace("https://cacontology.projectvic.org/trafficking#")
RECRUITMENT = Namespace("https://cacontology.projectvic.org/recruitment-networks#")
TACTICAL = Namespace("https://cacontology.projectvic.org/tactical#")


def value_errors(graph, schema):
    """Check explicit OWL property kind and direct XSD ranges, without coercion."""
    for subject, prop, obj in graph:
        if not tracked(prop):
            continue
        if isinstance(obj, Literal):
            if (prop, RDF.type, OWL.ObjectProperty) in schema:
                yield f"{subject} {prop}: expected a resource"
            if obj.ill_typed:
                yield f"{subject} {prop}: ill-typed literal for {obj.datatype}"
            datatype = obj.datatype or (RDF.langString if obj.language else XSD.string)
            for required in schema.objects(prop, RDFS.range):
                if str(required).startswith(str(XSD)) and datatype != required:
                    yield f"{subject} {prop}: expected {required}, got {datatype}"
        elif (prop, RDF.type, OWL.DatatypeProperty) in schema:
            yield f"{subject} {prop}: expected a literal"


def digest_errors(graph):
    """A placeholder or an incorrectly sized digest is not a hash."""
    sizes = {"MD5": 16, "SHA1": 20, "SHA224": 28, "SHA256": 32, "SHA384": 48, "SHA512": 64}
    for node in set(graph.subjects(RDF.type, TYPES.Hash)) | set(graph.subjects(TYPES.hashValue)):
        methods = list(graph.objects(node, TYPES.hashMethod))
        values = list(graph.objects(node, TYPES.hashValue))
        if len(methods) != 1 or len(values) != 1:
            yield f"{node}: expected exactly one hash method and value"
            continue
        expected = sizes.get(str(methods[0]).upper().replace("-", ""))
        raw = values[0].toPython()
        if not isinstance(raw, bytes) or not raw or (expected and len(raw) != expected):
            yield f"{node}: invalid digest for {methods[0]}"


class TestExampleValues(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = Graph()
        for path in fetch_upstream():
            cls.schema.parse(path)
        for path in (ROOT / "ontology").rglob("*.ttl"):
            if not path.name.endswith("-shapes.ttl"):
                cls.schema.parse(path)

    def test_all_shipped_data(self):
        for directory in (EXAMPLES, ROOT / "analytics_demonstration"):
            paths = sorted(p for p in directory.rglob("*") if p.suffix in {".ttl", ".jsonld"})
            self.assertTrue(paths, directory)
            for path in paths:
                with self.subTest(path=path.relative_to(ROOT)):
                    graph = data_graph(path)
                    self.assertTrue(graph, path)
                    self.assertEqual(list(value_errors(graph, self.schema)), [])
                    self.assertEqual(list(digest_errors(graph)), [])

    def test_valid_iri_wrong_value(self):
        for prop, obj in (
            (CORE.createdBy, Literal("an organization")),
            (OBSERVABLE.fullValue, URIRef("https://example.org/")),
            (OBSERVABLE.fullValue, Literal("https://example.org/", datatype=XSD.anyURI)),
            (IDENTITY.birthdate, Literal("2000-02-03", datatype=XSD.date)),
            (CORE.name, Literal("sample", lang="en")),
        ):
            with self.subTest(prop=prop, obj=obj):
                data = Graph().add((URIRef("urn:fixture:subject"), prop, obj))
                self.assertTrue(list(value_errors(data, self.schema)))
        valid = Graph().add((URIRef("urn:fixture:subject"), CORE.name, Literal("sample")))
        self.assertEqual(list(value_errors(valid, self.schema)), [])

    def test_incomplete_and_wrong_size_hash(self):
        node = URIRef("urn:fixture:digest")
        data = Graph().add((node, RDF.type, TYPES.Hash))
        data.add((node, TYPES.hashMethod, Literal("SHA-256")))
        self.assertTrue(list(digest_errors(data)))
        data.add((node, TYPES.hashValue, Literal("0011", datatype=XSD.hexBinary)))
        self.assertTrue(list(digest_errors(data)))

    def test_reproducible_simulated_verification(self):
        data = data_graph(EXAMPLES / "enhanced-investigation-lifecycle.ttl")
        digest = hashlib.sha256(b"CAC synthetic verification example").digest()
        for node in (CAC["source-hash-001"], CAC["verification-hash-001"]):
            self.assertEqual(data.value(node, TYPES.hashValue).toPython(), digest)

    def test_reporting_and_role_links_survive_migration(self):
        data = data_graph(EXAMPLES / "bushwick-case-example.ttl")
        ex = Namespace("https://example.org/bushwick-case/")
        role = ex["primary-victim-role"]
        self.assertIn((role, RDF.type, TRAFFICKING.TraffickingVictimRole), data)
        self.assertIn((ex["victim-jane-smith"], CAC.playsRole, role), data)
        self.assertIn((ex["social-worker-report"], RECRUITMENT.reportingStaffRole,
                       Literal("social_worker")), data)
        self.assertFalse(list(data.subjects(RDF.type, OWL.DatatypeProperty)))

    def test_hold_belongs_to_booking(self):
        data = data_graph(EXAMPLES / "miami-icac-felipe-lopez-example.ttl")
        bookings = set(data.subjects(TACTICAL.hasImmigrationHold))
        self.assertTrue(bookings)
        for booking in bookings:
            self.assertIn((booking, RDF.type, TACTICAL.BookingAction), data)

