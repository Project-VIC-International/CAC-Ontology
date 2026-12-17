"""Check every example against the combined CAC shapes, including legacy fragments."""
from collections import Counter
from pathlib import Path
import json
import sys

from pyshacl import validate
from rdflib import BNode, Graph, SH, RDF, URIRef

from check_undefined_terms import ROOT, data_graph

INVENTORY = Path(__file__).with_name("partial-examples.json")


def description(value):
    if value is None:
        return ""
    if isinstance(value, BNode):
        return "(anonymous)"
    return str(value).replace("https://cacontology.projectvic.org", "cac:").replace(
        "https://ontology.unifiedcyberontology.org/uco/", "uco:")


def profile(data, shapes):
    conforms, report, detail = validate(data, shacl_graph=shapes, inference="none",
                                       allow_warnings=True, allow_infos=True)
    if not isinstance(report, Graph) or not any(report.subjects(RDF.type, SH.ValidationReport)):
        raise ValueError(detail)
    counts = Counter()
    for result in report.subjects(SH.resultSeverity, SH.Violation):
        component = report.value(result, SH.sourceConstraintComponent)
        source = report.value(result, SH.sourceShape)
        # Identify a blank property shape by its named owner, path and constraint.
        owners = sorted(str(n) for n in shapes.subjects(SH.property, source) if isinstance(n, URIRef))
        owner = URIRef(owners[0]) if owners else source
        fields = [description(report.value(result, SH.focusNode)), description(owner),
                  description(report.value(result, SH.resultPath)), str(component).split("#")[-1]]
        counts[" | ".join(fields)] += 1
    if not conforms and not counts:
        raise ValueError(detail)
    return dict(sorted(counts.items()))


def scan():
    shapes = Graph()
    for path in sorted((ROOT / "ontology").rglob("*-shapes.ttl")):
        shapes.parse(path)
    if not any(shapes.subjects(RDF.type, SH.NodeShape)):
        raise ValueError("Empty shape set")
    files = sorted(p for p in (ROOT / "examples_knowledge_graphs").rglob("*")
                   if p.suffix in (".ttl", ".jsonld"))
    if not files:
        raise ValueError("No examples")
    partial = {}
    for path in files:
        result = profile(data_graph(path), shapes)
        name = path.relative_to(ROOT).as_posix()
        if result:
            partial[name] = result
            print(f"PARTIAL {name}: {sum(result.values())} findings", flush=True)
    print(f"Combined shapes: {len(files)-len(partial)} conforming, {len(partial)} partial")
    return partial


def main():
    expected = json.loads(INVENTORY.read_text(encoding="utf-8"))
    actual = scan()
    different = False
    for path in sorted(expected.keys() | actual.keys()):
        old, new = Counter(expected.get(path, {})), Counter(actual.get(path, {}))
        if new != old:
            different = True
            print(path, "new violations", dict(new - old), "resolved", dict(old - new))
    return int(different)


if __name__ == "__main__":
    sys.exit(main())
