# Reviewing a CAC change

A successful parse says the serialization is readable. Acceptance also depends on whether a term exists, whether the graph uses it in the right role, whether constraints run and whether the evidence supports the statement.

## Reproduce the release checks

Use separate clean environments for Python **3.13** and **3.14**. From the repository root, run the following in each.

```bash
python testing/audit_dependencies.py
python -m pip install --only-binary=:all: --require-hashes -r testing/requirements.txt
python -m pip check
python testing/validate_release.py
```

The [workflow](../.github/workflows/validate.yml) runs both interpreters with the latest available patch releases. The dependency audit checks pinned wheels against PyPI, including [project status](https://docs.pypi.org/api/index-api/), withdrawn files and [known advisories for each release](https://docs.pypi.org/api/json/). A failed lookup fails the audit. Refresh the lock by resolving wheels on both runners, reviewing package changes and comparing SHA-256 digests to PyPI. A package with platform-specific wheels also needs its `py3-none-any` hash. Check the [Python support calendar](https://devguide.python.org/versions/) before updating the matrix. Treat an active project as one support signal. Inspect the maintainers' release policy and security notices when accepting an update. An advisory feed cannot establish the absence of unknown defects.

The [optional demonstration lock](../testing/analytics-linux.txt) covers Linux x86-64 and both supported Python versions. Only install it when running the separate analytics demonstrations. Use the same audit and installation commands with that path. CI checks both locks on pull requests, release branches, tags, main and a weekly schedule. A new advisory must be addressed before publication. The optional Docker services use separate [deployment checks](../testing/DOCKER_README.md).

The first vocabulary check downloads 20 content-locked Turtle files covering UCO 1.5.0, CASE 1.5.0 and gUFO 1.0.0. A mismatch fails even for a cached file. For an offline review, populate `testing/.cache/upstream/` with verified copies first. Dependency advisory checks require connectivity.

## What the gate verifies

| Check | Rejection conditions |
| --- | --- |
| [Static checks](../testing/final_validation.py) | Invalid RDF, version drift, stale namespace patterns, malformed SPARQL operations or broken release references |
| [Declaration checks](../testing/check_undefined_terms.py) | Unresolved imports, undeclared predicates, types, schema references, compound shape paths, targets, context mappings or managed vocabulary in query algebra |
| [Source checks](../testing/test_reference_integrity.py) | Lost 3.1 declarations, missing labels or definitions, missing parent or property signature, or missing source IRI on new terms |
| [SHACL](../testing/shacl_validation.py) | Core or selected domain fixtures violate their expected profile or required inputs are missing |
| [Combined examples](../testing/example_profiles.py) | New or changed violations across every Turtle and JSON-LD example with all CAC shapes loaded, including changes to the [partial-record inventory](example-profiles.md) |
| Regression tests | Meta-SHACL errors, unbound prefixes, non-executable rules, incorrect query results, datatype conflicts, unverifiable test digests, or incorrect outcomes on targeted positive and negative fixtures |

The vocabulary checks use explicit declarations and the namespace of the declaring authority. A mention, label, shape or declaration inside an example cannot invent a term. The 3.1 identifier inventory protects compatibility. It grants no exceptions to the current reference check. Use `python testing/check_undefined_terms.py my-data.ttl` for a single data graph. Use the relevant SHACL profile separately to validate values and completeness.

## Reviewer procedure

1. **Start with the source.** Open the cited passage. Record its exact location, edition, date, applicable jurisdiction and the fact it supports. A reference to a prior shape substantiates earlier use of a term. It carries no independent authority for a legal rule, factual claim or numerical threshold. Record conflicting accounts separately.
2. **Check meaning.** Search all modules and the pinned upstream files. Expand each IRI. Verify class versus instance, role versus bearer, property direction, domain, range, units, cardinality, date precision and inheritance. Evaluate what an RDFS consumer would infer. Document the migration if any assertion will change.
3. **Demonstrate behavior.** Add a synthetic positive fixture and a query with a known result. Remove one necessary triple or change its type and assert the exact failing node and constraint. Include an unrelated record and a second module to expose overbroad targets. A successful empty validation is insufficient.
4. **Review the actual diff.** Inspect every new or removed shape, rule and query, including generated changes. Compare declared terms, active constraints, affected fixtures and the [migration ledger](example-migration.csv). Reject a new partial example, a suppressed failure or a placeholder fact added solely to pass validation. Remove resolved findings from the inventory with the corresponding fix.
5. **Record independent review.** The [PR template](../.github/pull_request_template.md) requests evidence, negative tests and review of AI-generated assertions. Separate the author's proposed mappings from a reviewer's assessment. Confirm privacy, uncertainty and attribution with a domain reviewer before relying on an example operationally.

## Scope

The full example pass uses explicit data, all CAC shapes, no inference and no rule materialization. Warnings and information messages do not fail this profile. Rules and embedded queries have separate execution tests. A schema with a consistent signature can still encode an incorrect idea. These checks do not certify factual accuracy, full OWL consistency, legal compliance or fitness for casework.

The example dashboard queries require an authorized input graph. They omit directly marked records where specified. A SPARQL filter does not implement access control, inherit all source restrictions or determine who may receive a result.
