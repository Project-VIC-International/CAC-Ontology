"""Parse query collections and embedded SHACL operations without executing remote calls."""
import re

from rdflib import RDF, RDFS, OWL, SH, URIRef
from rdflib.paths import Path
from rdflib.plugins.sparql import prepareQuery
from rdflib.plugins.sparql.parserutils import CompValue


def collection(source):
    """Read the repository's collection convention: operations begin at column 1."""
    starts = list(re.finditer(r"^(SELECT|ASK|CONSTRUCT|DESCRIBE)\b", source, re.M | re.I))
    if not starts:
        raise ValueError("No SPARQL operations")
    prologue = source[:starts[0].start()]
    for i, match in enumerate(starts):
        end = starts[i + 1].start() if i + 1 < len(starts) else len(source)
        body = re.sub(r"^\s*;\s*$", "", source[match.start():end], flags=re.M)
        yield i + 1, prepareQuery(prologue + body)


def embedded(graph):
    for kind in (SH.select, SH.construct, SH.ask):
        for node, source in graph.subject_objects(kind):
            bindings = dict(rdf=RDF, rdfs=RDFS, owl=OWL)
            for container in graph.objects(node, SH.prefixes):
                for decl in graph.objects(container, SH.declare):
                    bindings[str(graph.value(decl, SH.prefix))] = graph.value(decl, SH.namespace)
            owner = next(graph.subjects(None, node), node)
            yield owner, prepareQuery(str(source), initNs=bindings)


def terms(expression):
    """Include triples, property paths, FILTER/EXISTS, VALUES and CONSTRUCT templates."""
    if isinstance(expression, URIRef):
        yield expression
    elif isinstance(expression, Path):
        yield from terms(vars(expression))
    elif isinstance(expression, (dict, CompValue)):
        for value in expression.values():
            yield from terms(value)
    elif isinstance(expression, (list, tuple, set)):
        for value in expression:
            yield from terms(value)

