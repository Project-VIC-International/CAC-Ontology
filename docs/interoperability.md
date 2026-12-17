# Interoperability

CAC Ontology v3.2.0 uses CASE 1.5.0, UCO 1.5.0 and gUFO 1.0.0. Check the application’s actual import set, inference mode and validation profile before exchanging data.

## Ontology identity and versions

Use the stable ontology IRI as the subject of `owl:Ontology`. The version IRI identifies a release. This is an excerpt from the [core declaration](../ontology/cacontology-core.ttl).

```turtle
@prefix owl: <http://www.w3.org/2002/07/owl#> .

<https://cacontology.projectvic.org> a owl:Ontology ;
    owl:versionIRI <https://cacontology.projectvic.org/3.2.0> ;
    owl:versionInfo "3.2.0" .
```

Use the version IRIs for pinned ontology imports. Use the unversioned term namespaces in data and queries. A release-specific prefix can create a new, unresolved term even if the local name is correct.

| Vocabulary | Term namespace | Example term |
| --- | --- | --- |
| CAC core | `https://cacontology.projectvic.org#` | `CACInvestigation` |
| CAC semantic spine | `https://cacontology.projectvic.org/core#` | `InvestigativeAction` |
| CASE investigation | `https://ontology.caseontology.org/case/investigation/` | `Investigation` |
| UCO action | `https://ontology.unifiedcyberontology.org/uco/action/` | `startTime` |
| UCO core | `https://ontology.unifiedcyberontology.org/uco/core/` | `objectCreatedTime` |
| gUFO | `http://purl.org/nemo/gufo#` | `Event` |

### Migrating data from 3.1.0

1. Preserve the original graph and the source and version of each mapping. Expand JSON-LD terms and compare complete IRIs. Correct version segments in term prefixes while preserving pinned imports.
2. Check intended meaning, domain and range before changing predicates. For example, action times use `uco-action:startTime` and `uco-action:endTime`. UCO event times use the corresponding `uco-core:` properties. The creation time of an object is a separate fact.
3. Inspect channels and service links. The [platform module](../ontology/cacontology-platforms.ttl) uses `uco-observable:OnlineService` for migration endpoints. Review whether the original observation describes a service or something else.
4. Resolve any remaining unknown terms against the [current vocabulary](../ontology/). If the source cannot support a mapping, flag the record for review and keep the original evidence. Avoid declaring new terms in CASE or UCO namespaces.
5. Re-run the old and new application queries on representative data. Check expected rows, inferred types, missing values and shape results. Document any loss of precision, new warnings or incompatible assumptions.

## Alignment model

The [semantic spine](../ontology/cacontology-core-spine.ttl), introduced in v3.0.0, directly carries gUFO, UCO and CASE alignment axioms. The [gUFO bridge](../ontology/cacontology-bridge-gufo.ttl), [UCO bridge](../ontology/cacontology-bridge-uco.ttl) and [CASE bridge](../ontology/cacontology-bridge-case.ttl) contain additional mappings. Load a bridge when your profile needs those mappings.

Use a specific CAC domain class for each supported fact. Add explicit types when a validation profile requires them or when exchanging with a system that lacks the relevant class hierarchy. Inspect the [design](design.md) before changing the role and phase alignments, since this could change existing entailments.

The separate [UCO gUFO Profile](https://github.com/ucoProject/UCO-Profile-gufo) is outside the pinned CAC dependency set. If an application includes other profiles, test the resulting OWL axioms and SHACL constraints together. Extra disjointness or hierarchy axioms can change which records are valid.

## Serialization and validation

The release includes 53 ontology and alignment modules, 50 SHACL shape files, 67 top-level Turtle examples, 44 SPARQL files and six [JSON-LD contexts](../contexts/). Check the selected context’s expansion before relying on a compact name. Preserve datatypes, language tags, IRIs and distinct sources in round trips.

Use Python 3.13 or 3.14 from the repository root.

```bash
python testing/audit_dependencies.py
python -m pip install --require-hashes --only-binary=:all: -r testing/requirements.txt
python testing/validate_release.py
```

For an external Turtle graph, pass its path to `python testing/check_undefined_terms.py` and run pySHACL with the relevant profiles. See the [validation guide](validation.md) for the scope of the checks and the [user guide](user_doc.md) for a worked example. A successful reference check cannot establish support for a graph in a particular external application.

## Integration tooling

The [CASE-UCO-SDK](https://github.com/vulnmaster/CASE-UCO-SDK) can assist with term discovery and graph construction. Compare the SDK’s bundled vocabulary version with this release. If they differ, verify each term against the checked-out declarations and validate the resulting graph locally. See [agent guidance](../agent.md) for source handling, trust boundaries and human review.
