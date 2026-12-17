# CAC Ontology user guide

CAC Ontology **v3.2.0** models reports, investigations, evidence, analysis and safeguarding decisions as linked records. The release includes 53 ontology and alignment modules, 50 SHACL shape files, 67 Turtle examples, 44 SPARQL files and six JSON-LD contexts. The [validation guide](validation.md) explains what the checks cover.

## Quick start

Use Python 3.13 or 3.14 in a fresh virtual environment. From the repository root, install the pinned test dependencies and run the release checks.

```bash
git clone --branch v3.2.0 https://github.com/Project-VIC-International/CAC-Ontology.git
cd CAC-Ontology
python testing/audit_dependencies.py
python -m pip install --require-hashes --only-binary=:all: -r testing/requirements.txt
python testing/validate_release.py
```

The reference checker downloads pinned upstream Turtle files on its first run. It verifies the files against [SHA-256 digests](../testing/upstream-sha256.json) and caches them under `testing/.cache/upstream/`. A missing dependency or a changed digest warrants investigation. Run these checks before deploying a new release. You can use the local tools without a triple store.

## Work through a fictional case

Start with the [missing-child response](../examples_knowledge_graphs/missing-child-response.ttl). The child was seen at 15:05, the absence was discovered at 15:40, and the report arrived at 16:18. The different times answer different questions. Each time in this example uses the same UTC offset.

```turtle
@prefix ex: <https://example.org/missing-child/> .
@prefix mc: <https://cacontology.projectvic.org/missing-child#> .
@prefix core: <https://ontology.unifiedcyberontology.org/uco/core/> .
@prefix action: <https://ontology.unifiedcyberontology.org/uco/action/> .
@prefix identity: <https://ontology.unifiedcyberontology.org/uco/identity/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ex:child a identity:Person .
ex:officer a identity:Person .

ex:sighting a mc:LastSeenEvent ;
    rdfs:label "Witness sighting" ;
    core:startTime "2026-09-01T15:05:00-04:00"^^xsd:dateTime ;
    mc:missingChild ex:child .

ex:report a mc:MissingChildReport ;
    rdfs:label "Receipt of report" ;
    action:startTime "2026-09-01T16:18:00-04:00"^^xsd:dateTime ;
    action:performer ex:officer ;
    action:object ex:child ;
    mc:discoveredMissingTime "2026-09-01T15:40:00-04:00"^^xsd:dateTimeStamp ;
    mc:missingChild ex:child ;
    mc:reportsLastSeenEvent ex:sighting .
```

The sighting uses the UCO event clock. Receipt is an action with its own performer, object and start time. The discovery time is reported information. Keep each sighting and its source separately identifiable when accounts disagree.

### Check vocabulary, then constraints

```bash
python testing/check_undefined_terms.py examples_knowledge_graphs/missing-child-response.ttl
python -m pyshacl -s ontology/cacontology-missing-child-shapes.ttl examples_knowledge_graphs/missing-child-response.ttl
python -m unittest testing.test_missing_child
```

A misspelled class IRI can prevent a shape from targeting a record. The first command catches unresolved references in the checked vocabularies. The second applies the selected shapes. The tests also change the example to check that invalid records fail and time-sensitive warnings fire. For the full decision history, see [Missing-child response](missing-child.md).

### Query the same records

Run this query against the example above or the full file. Each row joins a report to a matching sighting for the same child.

```sparql
PREFIX mc: <https://cacontology.projectvic.org/missing-child#>
PREFIX core: <https://ontology.unifiedcyberontology.org/uco/core/>
PREFIX action: <https://ontology.unifiedcyberontology.org/uco/action/>

SELECT ?child ?lastSeen ?discovered ?received WHERE {
    ?report a mc:MissingChildReport ;
            mc:missingChild ?child ;
            mc:reportsLastSeenEvent ?event ;
            action:startTime ?received .
    ?event a mc:LastSeenEvent ; mc:missingChild ?child ; core:startTime ?lastSeen .
    OPTIONAL { ?report mc:discoveredMissingTime ?discovered }
}
ORDER BY ?received
```

The [timeline query](../example_SPARQL_queries/missing-child-timeline.rq) adds the US NCIC entry and retains reports with missing details. To run that file locally with RDFLib, use the following Python in the repository root.

```python
from pathlib import Path
from rdflib import Graph

data = Graph().parse("examples_knowledge_graphs/missing-child-response.ttl")
query = Path("example_SPARQL_queries/missing-child-timeline.rq").read_text(encoding="utf-8")
for row in data.query(query):
    print(row.child, row.received, row.entered)
```

Some [SPARQL files](../example_SPARQL_queries/) contain several queries for related questions. Submit one query at a time with its prefix declarations. Inspect the expected input graph and test the result set on known data before using a query operationally.

## Choose a model for the record

| Question | Where to start | Modeling choice |
| --- | --- | --- |
| What arrived at a hotline? | [Hotline lifecycle](../examples_knowledge_graphs/hotline-lifecycle.ttl) and [hotline vocabulary](../ontology/cacontology-hotlines.ttl) | Keep the report, reporter role, evidence, review and referral distinct. Use the declared status concepts. |
| What is the current investigation phase? | [Core](../ontology/cacontology-core.ttl) and [temporal module](../ontology/cacontology-temporal.ttl) | Keep phase history through `cac:hasPhase`. Link the active phase with `cac:currentPhase`. |
| Which action collected or transferred an item? | [Forensics shapes](../ontology/cacontology-forensics-shapes.ttl) | Use the UCO action properties for the object, instrument and start/end times. Preserve custody and provenance records. |
| What did a tool find, and what did an examiner conclude? | [Analytic claims and communications](analytic-claims.md) | Record observations, hypotheses, methods and competing evidence separately. Distinguish installed software, capability, execution and attribution. |
| How should a person's roles be recorded? | [Safeguarding](safeguarding.md) and [role example](../examples_knowledge_graphs/safeguarding-example.ttl) | A victim may also participate under coercion. Keep roles contextual and document the evidence for each. |
| Which action, order or outcome was recorded? | [Legal outcomes](../ontology/cacontology-legal-outcomes.ttl) and [synthetic legal example](../examples_knowledge_graphs/synthetic-legal-outcomes-core-example.ttl) | Separate orders and notices, charges, findings and sentences. |
| Which authorities coordinated a response? | [International coordination](../ontology/cacontology-international.ttl) and [multi-jurisdiction module](../ontology/cacontology-multi-jurisdiction.ttl) | Identify the actor, time and scope of each action. A modeled exchange carries no permission to share data. |
| Which institution, activity or role is relevant? | [Athletic](../ontology/cacontology-athletic-exploitation.ttl), [educational](../ontology/cacontology-educational-exploitation.ttl) and [institutional](../ontology/cacontology-institutional-exploitation.ttl) modules | Distinguish an institution, an individual role and an alleged event. |
| What was measured? | [Task force](../ontology/cacontology-taskforce.ttl), [victim impact](../ontology/cacontology-victim-impact.ttl) and [registry](../ontology/cacontology-sex-offender-registry.ttl) modules | Preserve the reporting period, population and source of each count. Review denominators and joins before calculating rates. |

### Hotline queries and disclosure

The [open reports query](../example_SPARQL_queries/find_open_reports.rq) returns up to 100 matching reports, including records without evidence links or a creation time. It excludes reports with a direct `uco-core:objectMarking` value. Treat missing markings as unknown. The query cannot enforce Traffic Light Protocol (TLP) sharing restrictions, evaluate all related objects or authorize disclosure. Restrict the input graph and review the returned fields before sharing results.

### Semantic spine and namespaces

The [semantic spine](../ontology/cacontology-core-spine.ttl), introduced in v3.0.0, provides shared classes for events, situations, roles, phases, artifacts and assessment results. For example, an investigation belongs to the core vocabulary `https://cacontology.projectvic.org#`, while the spine uses `https://cacontology.projectvic.org/core#`. The two namespaces differ.

```turtle
@prefix ex: <https://example.org/case/> .
@prefix cac: <https://cacontology.projectvic.org#> .
@prefix spine: <https://cacontology.projectvic.org/core#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ex:review a cac:CACInvestigation ;
    rdfs:label "Training investigation" ;
    cac:hasPhase ex:intake ;
    cac:currentPhase ex:intake .

ex:intake a cac:InitialPhase, spine:Phase ;
    rdfs:label "Initial review"@en ;
    cac:hasPhaseBeginPoint "2026-09-01T16:18:00-04:00"^^xsd:dateTimeStamp .
```

Use an instance namespace under your control. Check each class, property, range and shape against the local release. Use unversioned namespaces for terms even when imports specify CASE and UCO 1.5.0 or gUFO 1.0.0. See [Interoperability](interoperability.md) and [Namespaces](namespaces-and-prefixes.md).

## CaseLinker state machine extensions

For an offense trajectory, use `cac-core:precedes` to connect successive phase nodes. The [conditioning example](../examples_knowledge_graphs/conditioning-phase-offense-trajectory-example.ttl) uses the grooming domain type alongside `cac-core:Phase` so the phase is explicit for validators without inference. Use `cac-core:conditioningMode` only when the source supports the selected mode. A missing stage may reflect incomplete evidence.

The [transition example](../examples_knowledge_graphs/caselinker-state-machine-extensions-example.ttl) illustrates a coercion cycle, channel migration and affordance misuse. The [account replacement example](../examples_knowledge_graphs/caselinker-account-replacement-example.ttl) illustrates the corresponding grooming event. Inspect the [phase queries](../example_SPARQL_queries/conditioning-phase-analytics.rq) and [transition queries](../example_SPARQL_queries/caselinker-state-machine-analytics.rq) alongside the tests.

```bash
python -m unittest testing.test_conditioning_phase testing.test_state_machine_extensions
```

## JSON-LD and exchange

The six [contexts](../contexts/) cover grooming, sextortion, platforms, legal outcomes, US NCMEC and state machine extensions. Check the expanded IRIs in the destination graph. Where a context lacks a term, use the full IRI or a reviewed local mapping. The [analytic claims JSON-LD](../examples_knowledge_graphs/analytic-claims.jsonld) and [corresponding Turtle](../examples_knowledge_graphs/analytic-claims.ttl) provide an exchange example.

## Troubleshooting and contributions

| Symptom | What to check |
| --- | --- |
| Turtle parses but a query misses a fact | Compare the full IRIs, including spelling, case, slash or hash and any accidental version segment. Verify that the query uses the correct graph. |
| Validation succeeds on implausible data | Check that the shape actually selected the focus node. Add a failing mutation and verify the focus node, severity and violated condition. |
| A valid example fails after adding another module | Inspect the newly selected shapes, class hierarchy, graph imports, required properties and datatypes. Reproduce with the smallest combination of modules. |
| A SPARQL constraint fails only when executed | Verify the query syntax and its own prefix declarations. A Turtle prefix alone does not bind a SHACL query. |
| An example needs a term absent from the ontology | Check for an existing equivalent. Document a proposed extension and its source before adding a new term. Never invent upstream vocabulary. |

For a change, include the supporting source, a small example, an executable question and positive and negative tests. Follow the [contributing guide](../CONTRIBUTING.md) and [validation guide](validation.md). Report defects in [GitHub issues](https://github.com/Project-VIC-International/CAC-Ontology/issues) with a redacted or fictional reproducer. See the [changelog](../CHANGELOG.md) and [project license](../license.md).
