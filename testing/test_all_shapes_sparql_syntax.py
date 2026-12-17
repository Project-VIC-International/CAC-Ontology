"""Compile embedded queries from their own declarations, then run them in pySHACL.

The runtime probe gives every owner a synthetic focus node. Violations on
deliberately incomplete probes are expected. The positive and negative data
fixtures in the other tests check conformance separately.
"""
from pathlib import Path
import unittest

from pyparsing import ParseBaseException, ParseResults
from pyshacl import validate
from rdflib import Graph, Literal, OWL, RDF, RDFS, SH, URIRef, Variable, XSD
from rdflib.plugins.sparql import prepareQuery
from rdflib.plugins.sparql.parser import parseQuery
from rdflib.plugins.sparql.parserutils import CompValue


ONTOLOGY = Path(__file__).resolve().parents[1] / "ontology"
FORMS = {SH.select: "SelectQuery", SH.ask: "AskQuery", SH.construct: "ConstructQuery"}


def expressions(obj):
    """Walk parsed syntax, before RDFLib supplies its built-in namespace aliases."""
    if isinstance(obj, CompValue):
        yield obj
        for child in obj.values():
            yield from expressions(child)
    elif isinstance(obj, (list, tuple, ParseResults)):
        for child in obj:
            yield from expressions(child)


def compile_query(graph, node, kind, body):
    # A Turtle @prefix is not a declaration in the SHACL graph.
    prefixes = dict(rdf=str(RDF), rdfs=str(RDFS), owl=str(OWL))

    def bind(name, iri):
        if name in prefixes and prefixes[name] != iri:
            raise ValueError(f"conflicting SPARQL prefix {name}: {iri}")
        prefixes[name] = iri

    for container in graph.objects(node, SH.prefixes):
        declarations = set(graph.objects(container, SH.declare))
        if not declarations:
            raise ValueError(f"missing sh:declare on {container}")
        for decl in declarations:
            key = graph.value(decl, SH.prefix, any=False)
            iri = graph.value(decl, SH.namespace, any=False)
            if (not isinstance(key, Literal) or key.language or key.datatype not in (None, XSD.string)
                    or not isinstance(iri, Literal) or iri.datatype != XSD.anyURI):
                raise ValueError(f"invalid sh:declare {key!r}, {iri!r}")
            bind(str(key), str(iri))

    syntax = parseQuery(str(body))
    if syntax[1].name != FORMS[kind]:
        raise ValueError(f"{kind} needs {FORMS[kind]}, got {syntax[1].name}")
    for item in expressions(syntax):
        if item.name == "PrefixDecl":
            bind(item.prefix or "", str(item.iri))
        elif item.name == "pname" and (item.prefix or "") not in prefixes:
            raise ValueError(f"undeclared prefix {item.prefix}:")
        elif item.name in {"ServiceGraphPattern", "DatasetClause"}:
            raise ValueError("SHACL validation must use only the supplied graph")
    prepared = prepareQuery(str(body), initNs=prefixes)
    if kind == SH.select and Variable("this") not in prepared.algebra.PV:
        raise ValueError("a SHACL SELECT constraint must project its focus node")
    return prepared


class TestAllShapesSparqlSyntax(unittest.TestCase):
    def test_shapes(self):
        union = Graph()
        counts = dict.fromkeys(FORMS, 0)
        for path in sorted(ONTOLOGY.glob("*-shapes.ttl")):
            graph = Graph().parse(path)
            for kind in FORMS:
                for node, query in graph.subject_objects(kind):
                    owner = next(graph.subjects(None, node), node)
                    try:
                        compile_query(graph, node, kind, query)
                    except Exception as exc:
                        self.fail(f"{path.name}, {owner}, {kind}: {exc}")
                    counts[kind] += 1
            for owner, rule in graph.subject_objects(SH.rule):
                self.assertIn((rule, RDF.type, SH.SPARQLRule), graph, f"{path.name}: {owner}")
                self.assertIsNotNone(graph.value(rule, SH.construct, any=False), owner)
            for owner, constraint in graph.subject_objects(SH.sparql):
                self.assertIsNotNone(graph.value(constraint, SH.select, any=False), owner)
            union += graph

        self.assertGreater(counts[SH.select], 0)
        self.assertGreater(counts[SH.construct], 0)
        # Check the actual shapes against the W3C shapes graph before adding probes.
        _, report, detail = validate(Graph(), shacl_graph=union, meta_shacl=True)
        self.assertIsInstance(report, Graph, detail)
        owners = set(union.subjects(SH.sparql)) | set(union.subjects(SH.rule))
        for index, shape in enumerate(owners):
            union.add((shape, SH.targetNode, URIRef(f"urn:cac:probe:{index}")))
        _, report, detail = validate(Graph(), shacl_graph=union, advanced=True, abort_on_first=False)
        self.assertIsInstance(report, Graph, detail)
        self.assertTrue(any(report.subjects(RDF.type, SH.ValidationReport)), detail)

    def test_bad_queries_fail_closed(self):
        for kind, body in (
            (SH.select, "SELECT ?other WHERE { ?other a ?t }"),
            (SH.select, "SELECT $this WHERE { $this ex:unknown ?o }"),
            (SH.select, "SELECT $this WHERE { $this xsd:string ?o }"),
            (SH.select, "SELECT $this WHERE { $this a ?o ; ?o a ?k . }"),
            (SH.select, "SELECT $this WHERE { SERVICE <https://example.invalid/> {} }"),
            (SH.construct, "INSERT { $this a ?t } WHERE { $this a ?t }"),
            (SH.construct, "SELECT $this WHERE { $this a ?t }"),
        ):
            with self.subTest(body=body), self.assertRaises((ValueError, ParseBaseException)):
                compile_query(Graph(), URIRef("urn:query"), kind, body)


if __name__ == "__main__":
    unittest.main()
