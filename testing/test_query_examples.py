"""Exercise the published dashboard queries on a small fictional graph."""
import unittest
from rdflib import Graph, RDF, RDFS, SH, OWL, XSD, URIRef

from check_undefined_terms import ROOT
from query_terms import collection
from upstream import fetch_upstream


def rows(graph, name, index=0):
    text = (ROOT / "example_SPARQL_queries" / f"find_{name}.rq").read_text(encoding="utf-8")
    query = list(collection(text))[index][1]
    return list(graph.query(query))


class TestQueryExamples(unittest.TestCase):
    def setUp(self):
        self.data = Graph().parse(data="""
        @prefix ex: <urn:example:> .
        @prefix hot: <https://cacontology.projectvic.org/hotlines#> .
        @prefix cac: <https://cacontology.projectvic.org#> .
        @prefix core: <https://ontology.unifiedcyberontology.org/uco/core/> .
        @prefix action: <https://ontology.unifiedcyberontology.org/uco/action/> .
        @prefix location: <https://ontology.unifiedcyberontology.org/uco/location/> .
        @prefix obs: <https://ontology.unifiedcyberontology.org/uco/observable/> .
        @prefix types: <https://ontology.unifiedcyberontology.org/uco/types/> .
        ex:r hot:status hot:status-reopened ; hot:reportedBy ex:a ;
             hot:receivedBy ex:org ; hot:hasEvidence ex:e ;
             hot:linkedInvestigation ex:case ; hot:triggersAction ex:f .
        ex:s hot:status hot:status-new ; hot:hasEvidence ex:e .
        ex:marked hot:status hot:status-new ; core:objectMarking ex:restricted .
        ex:closed hot:status hot:status-closed .
        ex:a a hot:AutomatedReporterAgent .
        ex:org cac:located_at [ core:hasFacet [ location:country "US" ] ] .
        ex:f a hot:ForwardToLEAction ; hot:forwardsTo ex:agency .
        ex:agency cac:located_at [ core:hasFacet [ location:country "CA" ] ] .
        ex:case cac:hasStep ex:rescue .
        ex:rescue a cac:VictimRescueAction ; cac:rescuedVictim ex:p ; action:performer ex:agency .
        ex:event a cac:LiveStreamingCSA ; cac:usesChannel ex:channel .
        ex:e core:hasFacet [ obs:hash [ a types:Hash ; types:hashMethod "SHA-256" ;
            types:hashValue "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" ] ] .
        """, format="turtle")

    def test_marked_open_and_closed(self):
        self.assertEqual({str(r.report) for r in rows(self.data, "open_reports")},
                         {"urn:example:r", "urn:example:s"})
        self.assertEqual([str(r.report) for r in rows(self.data, "unhandled_reports")], ["urn:example:s"])
        self.assertEqual(len(rows(self.data, "report_statistics")), 3)

    def test_joins_require_recorded_links(self):
        for name in ("cross_border_actions", "automated_reports", "rescue_chains",
                     "rescue_statistics", "live_stream_incidents", "duplicate_evidence"):
            with self.subTest(query=name):
                self.assertEqual(len(rows(self.data, name)), 1)
        for name in ("automated_reports", "rescue_statistics"):
            self.assertEqual(len(rows(self.data, name, 1)), 1)
        self.data.remove((URIRef("urn:example:s"), None, None))
        self.assertFalse(rows(self.data, "duplicate_evidence"))
        self.data.remove((URIRef("urn:example:case"), None, None))
        self.assertFalse(rows(self.data, "rescue_chains"))


class TestRangeAlignment(unittest.TestCase):
    def test_simple_paths_match_declared_datatypes(self):
        schema = Graph()
        for path in fetch_upstream():
            schema.parse(path)
        for path in (ROOT / "ontology").glob("*.ttl"):
            if not path.name.endswith("-shapes.ttl"):
                schema.parse(path)
        for path in (ROOT / "ontology").glob("*-shapes.ttl"):
            graph = Graph().parse(path)
            for node, prop in graph.subject_objects(SH.path):
                if not isinstance(prop, URIRef):
                    continue
                datatype = graph.value(node, SH.datatype)
                if datatype:
                    self.assertNotIn((prop, RDF.type, OWL.ObjectProperty), schema, path.name)
                for declared in schema.objects(prop, RDFS.range):
                    if str(declared).startswith(str(XSD)):
                        self.assertIsNone(graph.value(node, SH["class"]), f"{path.name}: {prop}")
                        if datatype:
                            self.assertEqual(datatype, declared, f"{path.name}: {prop}")

