"""Validate references by role across schema, shapes, data, contexts and queries.

Run with no paths to scan the release. Explicit paths check individual data graphs.
There is no baseline or exemption for vocabulary redeclared by an example.
"""
import argparse
import json
from pathlib import Path
import sys

from rdflib import BNode, Graph, OWL, RDF, RDFS, SH, URIRef
from rdflib.plugins.shared.jsonld.context import Context

from query_terms import collection, embedded, terms
from upstream import CHECKED_NAMESPACES, fetch_upstream

ROOT = Path(__file__).resolve().parents[1]
VERSION = "3.2.0"
CLASSES = {RDFS.Class, OWL.Class, RDFS.Datatype}
PROPERTIES = {RDF.Property, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty,
              OWL.TransitiveProperty, OWL.SymmetricProperty, OWL.AsymmetricProperty,
              OWL.ReflexiveProperty, OWL.IrreflexiveProperty, OWL.FunctionalProperty,
              OWL.InverseFunctionalProperty}
CLASS_REFS = {RDF.type, RDFS.domain, RDFS.range, RDFS.subClassOf, OWL.equivalentClass,
              OWL.disjointWith, OWL.onClass, OWL.allValuesFrom, OWL.someValuesFrom,
              SH.targetClass, SH["class"], SH.datatype}
PROPERTY_REFS = {RDFS.subPropertyOf, OWL.equivalentProperty, OWL.inverseOf, OWL.onProperty,
                 OWL.annotatedProperty, SH.targetSubjectsOf, SH.targetObjectsOf,
                 SH.equals, SH.disjoint, SH.lessThan, SH.lessThanOrEquals}
PATH_OPERATORS = {SH.inversePath, SH.zeroOrMorePath, SH.oneOrMorePath, SH.zeroOrOnePath}


def tracked(node):
    return isinstance(node, URIRef) and str(node).startswith(CHECKED_NAMESPACES)


class Vocabulary:
    def __init__(self):
        self.classes = set()
        self.properties = set()
        self.terms = set()
        self.versions = {URIRef(str(SH))}

    def register(self, graph, local=True):
        # A CAC stub must never authorize an invented external identifier.
        for subject, kind in graph.subject_objects(RDF.type):
            if not tracked(subject) or str(subject).startswith(CHECKED_NAMESPACES[0]) != local:
                continue
            if kind in CLASSES:
                self.classes.add(subject)
            if kind in PROPERTIES:
                self.properties.add(subject)
            if kind in CLASSES | PROPERTIES or kind == OWL.NamedIndividual or tracked(kind):
                self.terms.add(subject)
        self.versions.update(graph.objects(None, OWL.versionIRI))

    def check(self, node, kind="term"):
        allowed = {"class": self.classes, "property": self.properties, "term": self.terms}[kind]
        if tracked(node) and node not in allowed:
            yield f"undeclared {kind} <{node}>"

    def path(self, graph, node, ancestors=()):
        if node in ancestors:
            raise ValueError("Recursive SHACL path")
        if not isinstance(node, BNode):
            yield from self.check(node, "property")
            return
        parents = (*ancestors, node)
        for op in PATH_OPERATORS:
            for value in graph.objects(node, op):
                yield from self.path(graph, value, parents)
        for group in [node, *graph.objects(node, SH.alternativePath)]:
            for child in graph.items(group):
                yield from self.path(graph, child, parents)

    def audit(self, graph, schema=False):
        for s, p, o in graph:
            yield from self.check(p, "property")
            if p == RDF.type or schema and p in CLASS_REFS:
                yield from self.check(o, "class")
            if p == OWL.imports and o not in self.versions:
                yield f"unresolved import <{o}>"
            if not schema:
                continue
            if p in PROPERTY_REFS:
                yield from self.check(o, "property")
            if p == SH.path:
                yield from self.path(graph, o)
            if p in (OWL.unionOf, OWL.intersectionOf, OWL.disjointUnionOf):
                for member in graph.items(o):
                    yield from self.check(member, "class")
            if p in (RDFS.subClassOf, OWL.equivalentClass):
                yield from self.check(s, "class")
            if p in (RDFS.subPropertyOf, RDFS.domain, RDFS.range, OWL.inverseOf):
                yield from self.check(s, "property")

    def queries(self, operations):
        for key, operation in operations:
            for iri in set(terms(operation.algebra)):
                # Prefix strings used for namespace comparisons are not vocabulary.
                if str(iri).endswith(("#", "/")):
                    continue
                for problem in self.check(iri):
                    yield f"{key}: {problem}"


def local_json(path):
    """Restrict JSON-LD inputs to inline contexts, including nested nodes."""
    data = json.loads(path.read_text(encoding="utf-8"))

    def visit(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "@import" or key == "@context" and not isinstance(value, dict):
                    raise ValueError(f"{path}: use only inline JSON-LD context objects")
                visit(value)
        elif isinstance(node, list):
            for value in node:
                visit(value)
    if isinstance(data, dict) and isinstance(data.get("@context"), str):
        target = (path.parent / data["@context"]).resolve()
        if target.parent != (ROOT / "contexts").resolve() or target.suffix != ".jsonld":
            raise ValueError(f"{path}: expected a shipped JSON-LD context")
        data["@context"] = json.loads(target.read_text(encoding="utf-8"))["@context"]
    visit(data)
    return data


def data_graph(path):
    if path.suffix == ".jsonld":
        return Graph().parse(data=json.dumps(local_json(path)), format="json-ld")
    return Graph().parse(path, format="turtle")


def audit_context(vocab, path):
    context = Context(local_json(path)["@context"])
    for name, definition in context.terms.items():
        if definition.id and not definition.id.endswith(("#", "/")):
            yield from vocab.check(URIRef(definition.id))
        if definition.type and isinstance(definition.type, str):
            yield from vocab.check(URIRef(definition.type), "class")


def run(paths):
    vocab = Vocabulary()
    for path in fetch_upstream():
        vocab.register(Graph().parse(path), local=False)
    modules = {}
    for path in sorted((ROOT / "ontology").rglob("*.ttl")):
        graph = Graph().parse(path)
        modules[path] = graph
        if not path.name.endswith("-shapes.ttl"):
            vocab.register(graph)
    problems = set()

    def add(path, errors):
        label = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
        problems.update(f"{label}: {error}" for error in errors)

    if not paths:
        seen = {}
        for path, graph in modules.items():
            ontology, = graph.subjects(RDF.type, OWL.Ontology)
            version, = graph.objects(ontology, OWL.versionIRI)
            info, = graph.objects(ontology, OWL.versionInfo)
            if str(info) != VERSION or str(version) != f"{ontology}/{VERSION}" or version in seen:
                add(path, [f"duplicate or inconsistent ontology version {version} ({info})"])
            seen[version] = path
        vocab.versions.update(seen)
        for path, graph in modules.items():
            add(path, vocab.audit(graph, schema=True))
            add(path, vocab.queries(embedded(graph)))
        for path in sorted((ROOT / "example_SPARQL_queries").rglob("*.rq")):
            add(path, vocab.queries(collection(path.read_text(encoding="utf-8"))))
        for path in sorted((ROOT / "contexts").rglob("*.jsonld")):
            add(path, audit_context(vocab, path))
        paths = sorted(ROOT.glob("*.ttl"))
        for folder in ("examples_knowledge_graphs", "analytics_demonstration"):
            for pattern in ("*.ttl", "*.jsonld"):
                paths.extend(sorted((ROOT / folder).rglob(pattern)))
    if not paths or not modules or not vocab.classes or not vocab.properties:
        raise ValueError("Required release inputs missing")
    for path in paths:
        add(path, vocab.audit(data_graph(path)))
    for problem in sorted(problems):
        print(problem)
    print(f"{len(modules)} modules, {len(paths)} data files, {len(problems)} reference errors")
    return int(bool(problems))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-baseline", action="store_true", help="Always enforced")
    parser.add_argument("files", nargs="*", type=Path)
    sys.exit(run(parser.parse_args().files))
