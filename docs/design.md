# CAC Ontology design

CAC Ontology **v3.2.0** extends CASE and UCO 1.5.0 and aligns with gUFO 1.0.0. Its semantic spine was introduced in v3.0.0. A shared vocabulary helps investigators, advocates, analysts and developers interpret the same records while keeping observations, individual assessments and decisions distinguishable.

## Repository structure

| Directory | Contents | Purpose |
| --- | --- | --- |
| [Ontology](../ontology/) | 53 ontology and alignment modules and 50 SHACL shape files | OWL declarations, imports, relationships and constraints |
| [Example graphs](../examples_knowledge_graphs/) | 67 top-level Turtle examples and selected JSON-LD representations | Illustrate modeling choices and exercise specific profiles |
| [SPARQL](../example_SPARQL_queries/) | 44 query files | Answer competency questions. A file can contain several separate queries. |
| [Contexts](../contexts/) | Six JSON-LD contexts | Map selected compact terms to stable IRIs |
| [Testing](../testing/) | Release checks and regression tests | Check declarations, term usage, query syntax and behavior on selected data |

A file count describes packaging. Individual modules need different amounts of validation. For example, forensics includes additional shapes while bridge modules express alignment axioms.

## How modules fit together

The arrows below show example dependencies. Check each module’s `owl:imports` for its actual dependency list.

```mermaid
flowchart TD
    Domain["Domain classes"] --> Spine["CAC semantic spine"]
    Domain --> External["CASE and UCO terms"]
    Spine --> External
    Spine --> GUFO["gUFO"]
    Bridge["Alignment bridges"] --> Spine
    Shapes["SHACL profiles"] --> Domain
```

The [core](../ontology/cacontology-core.ttl) and the [spine](../ontology/cacontology-core-spine.ttl) have distinct namespaces. The spine carries direct alignment axioms. Additional [CASE](../ontology/cacontology-bridge-case.ttl), [UCO](../ontology/cacontology-bridge-uco.ttl) and [gUFO](../ontology/cacontology-bridge-gufo.ttl) bridges document mappings. Domain modules can reference upstream terms directly, so an upstream change can affect imports, module axioms, shapes, contexts, data and queries.

### Module selection

| Area | Examples of modules and modeling scope |
| --- | --- |
| Intake | [Hotlines](../ontology/cacontology-hotlines.ttl) covers reporting and review. [US NCMEC](../ontology/cacontology-us-ncmec.ttl) adds program-specific vocabulary. |
| Investigation | [Temporal](../ontology/cacontology-temporal.ttl), [case management](../ontology/cacontology-case-management.ttl) and [coordination](../ontology/cacontology-investigation-coordination.ttl) describe actions, phases and assignments. |
| Response | [Missing child](missing-child.md) separates sightings, report receipt, decisions, leads and search outcomes. [Stranger abduction](../ontology/cacontology-stranger-abduction.ttl) addresses a narrower scenario. |
| Evidence | [Physical evidence](../ontology/cacontology-physical-evidence.ttl) and [forensics](../ontology/cacontology-forensics.ttl) describe items and handling. [Claims and communications](analytic-claims.md) distinguish inferences, evidence and interpretations. |
| Incidents and roles | [Grooming](../ontology/cacontology-grooming.ttl), [sextortion](../ontology/cacontology-sextortion.ttl), [production](../ontology/cacontology-production.ttl) and [athletic exploitation](../ontology/cacontology-athletic-exploitation.ttl) describe specific scenarios. |
| Protection | [Safeguarding](safeguarding.md) covers contextual roles, non-charging instruments, prevention audiences and related changes. |
| Legal and regional context | [Legal outcomes](../ontology/cacontology-legal-outcomes.ttl), [international coordination](../ontology/cacontology-international.ttl) and [legal harmonization](../ontology/cacontology-legal-harmonization.ttl) describe different jurisdictions and processes. |

## Semantic spine

The `cac-core:` namespace is `https://cacontology.projectvic.org/core#`. The `cac:` namespace is `https://cacontology.projectvic.org#`. Select a domain class for a specific fact and use spine classes for cross-domain queries or when a profile requires an explicit type.

| Spine class | Selected direct parents | Typical use |
| --- | --- | --- |
| `cac-core:Phase` | `cac-core:Entity`, `gufo:Phase` | A stage in a lifecycle or trajectory |
| `cac-core:ConditioningPhase` | `cac-core:Phase` | A preparatory stage in an offense trajectory |
| `cac-core:Role` | `cac-core:Entity`, `gufo:Role`, `uco-role:Role` | A role within a particular context |
| `cac-core:Event` | `cac-core:Occurrent`, `gufo:Event` | An occurrence or action |
| `cac-core:InvestigativeAction` | `cac-core:Event`, `investigation:InvestigativeAction`, `uco-action:Action` | One investigative step |
| `cac-core:LegalEvent` | `cac-core:Event` | A hearing or filing |
| `cac-core:Artifact` | `cac-core:EnduringEntity`, `uco-observable:ObservableObject` | An inspectable item |
| `cac-core:AssessmentResult` | `cac-core:EnduringEntity` | An assessment or analytical finding |
| `cac-core:Situation` | `cac-core:Entity`, `gufo:Situation` | A state of affairs |

The v3.x design retains the existing gUFO role and phase alignments. A role can change over time. A validator needs information about the underlying context to evaluate conflicting assignments. For example, the same person can be a victim and a coerced participant in one incident. A blanket exclusion can reject such records.

### Domain classes and parents

The table lists selected asserted parents. Look up other parents and axioms in the linked modules. All CAC namespaces below use `https://cacontology.projectvic.org` followed by the suffix in the first column.

| IRI suffix | Selected direct parents |
| --- | --- |
| [`#CACInvestigation`](../ontology/cacontology-core.ttl) | `cac-core:EnduringEntity`, `investigation:Investigation` |
| [`#InitialPhase`, `#AnalysisPhase`, `#LegalProcessPhase`](../ontology/cacontology-core.ttl) | `cac-core:Phase` |
| [`#InvestigatorRole`, `#VictimRole`](../ontology/cacontology-core.ttl) | `cac-core:Role` |
| [`/hotlines#HotlineReport`](../ontology/cacontology-hotlines.ttl) | `uco-observable:Observation`, `cac-core:Situation` |
| [`/hotlines#EvidenceItem`](../ontology/cacontology-hotlines.ttl) | `cac-core:Artifact` |
| [`/hotlines#HotlineAction`](../ontology/cacontology-hotlines.ttl) | `cac-core:CoordinationEvent` |
| [`/production#ProductionOffense`](../ontology/cacontology-production.ttl) | `cac-core:ExploitationEvent`, `uco-action:Action` |
| [`/custodial#CustodialRelationship`](../ontology/cacontology-custodial.ttl) | `uco-core:Relationship`, `cac-core:EnduringEntity` |
| [`/athletic#AthleticCoachingExploitation`](../ontology/cacontology-athletic-exploitation.ttl) | `cac-core:Event` |
| [`/victim-impact#VictimImpactAssessment`](../ontology/cacontology-victim-impact.ttl) | `uco-observable:ObservableObject`, `cac-core:AssessmentResult` |
| [`/taskforce#TaskForceOperation`](../ontology/cacontology-taskforce.ttl) | `cac-core:InvestigativeAction` |

The grooming module provides a concrete example of a situation anchored to the spine.

```turtle
@prefix grooming: <https://cacontology.projectvic.org/grooming#> .
@prefix cac-core: <https://cacontology.projectvic.org/core#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

grooming:OnlineGroomingSituation rdfs:subClassOf cac-core:Situation .
```

### Phases and trajectories

Use `cac:currentPhase` for the active investigation phase and `cac:hasPhase` to relate the investigation to its phases. Phase timestamps use `cac:hasPhaseBeginPoint` and `cac:hasPhaseEndPoint`. Keep the investigation’s progress separate from the events under investigation.

An [offense trajectory](../examples_knowledge_graphs/conditioning-phase-offense-trajectory-example.ttl) orders phases with `cac-core:precedes`. A grooming `ConditioningPhase` is also a `cac-core:ConditioningPhase` by subclassing. The example asserts `cac-core:Phase` explicitly for use without inference. The `cac-core:conditioningMode` property records the documented mechanism. Preserve separately supported stages such as isolation or sexualization. See the [glossary](glossary.md).

### Design history

The early design work addressed investigation roles and phases, then temporal modeling and integration patterns. The [temporal](../ontology/cacontology-temporal.ttl) and [integration patterns](../ontology/cacontology-integration-patterns.ttl) modules retain that work. The v3.0.0 spine introduced common anchors. The 3.2.0 release retains that architecture and corrects references to undeclared terms.

The v2.2.0 Utah work raised questions about registration history, release conditions, concurrent sentences and offline grooming. Check the current declarations in the [registry](../ontology/cacontology-sex-offender-registry.ttl), [legal outcomes](../ontology/cacontology-legal-outcomes.ttl) and [grooming](../ontology/cacontology-grooming.ttl) modules before translating a proposed term from an older design discussion. A historical proposal alone does not establish a class or property.

## Validation design

Run `python -m pip install --require-hashes --only-binary=:all: -r testing/requirements.txt` under Python 3.13 or 3.14 and `python testing/validate_release.py` from the root. The [validation guide](validation.md) describes the release workflow.

1. Parse the release files and verify identity, versions and references against declarations from the local ontology and the pinned upstream sources.
2. Check the expected role of each reference. For example, an IRI used as a SHACL target class must identify a class. A simple property path must identify a property. A shape or an example cannot establish its own upstream vocabulary.
3. Prepare SPARQL constraints using their declared query prefixes. Parsing the enclosing Turtle only proves that the query is a literal. Test its behavior on matching and nonmatching records.
4. Apply relevant profiles to examples. Test valid and invalid variants and combinations of modules. Include unrelated records to expose targets that are too broad.
5. Have a reviewer verify source evidence, interpretation and scope. Review the domain and range of replacements, especially where changing a predicate could infer an unintended role or type.

Record warnings, the selected shape set, the import set and the inference mode. An application can add stricter profile constraints. A release check cannot establish factual accuracy, completeness of a case or consistency under every possible reasoner.

## Integration and deployment

Use the [interoperability guide](interoperability.md) for version IRIs, bridges and contexts. Consumer applications supply storage, APIs, access controls and operational monitoring. A standalone application may choose a local RDF library. A shared deployment may use a triple store, bulk ingestion, a SPARQL endpoint and managed backups.

### Security design

Restrict access before querying. Minimize personal information, keep source records in controlled storage, log disclosures and apply the relevant retention and sharing rules. If a deployment uses the Traffic Light Protocol (TLP), its policy and middleware must evaluate the applicable markings and authorization for each exchange.

The [open reports query](../example_SPARQL_queries/find_open_reports.rq) filters direct `uco-core:objectMarking` values. It cannot enforce a confidentiality tier, check inherited or related restrictions or authorize export. An unmarked graph still requires review.

### Performance and maintenance

The [product requirements](PRD.md) record historical performance targets for consuming systems. Measure a proposed deployment with its actual graph, indexes, inference settings and concurrency. Publish the query, expected results, dataset size and execution environment with any performance claim.

Review upstream changes across all affected modules. Update [release notes](../CHANGELOG.md), [usage examples](user_doc.md) and compatibility guidance when assumptions or validation outcomes change. Use feedback from adopters to turn defects into regression tests. Areas for future work include regional extensions, more context coverage and more representative profile tests.
