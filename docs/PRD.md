# CAC Ontology product requirements

This document records requirements and longer-term targets. For shipped functionality and test coverage, see the [user guide](user_doc.md), [validation guide](validation.md) and [changelog](../CHANGELOG.md).

## Overview

CAC Ontology v3.2.0 describes information exchanged among investigators, forensic examiners, advocates and other participants in Crimes Against Children cases. The release includes 53 ontology and alignment modules, 50 SHACL shape files, 67 top-level Turtle examples, 44 SPARQL files and six JSON-LD contexts. It retains the semantic spine introduced in v3.0.0 and pins CASE and UCO to 1.5.0 and gUFO to 1.0.0.

## Target Users

The project serves the following groups.

1. Investigators
2. Forensic examiners
3. Prosecutors
4. Victim advocates and support organizations
5. Hotline and intake personnel
6. Platform trust and safety teams
7. Educators and researchers
8. NGOs and nonprofits
9. Intelligence and analysis teams
10. Policy and compliance teams
11. Software vendors and integrators
12. AI agent development tools

## Core Requirements

### 1. Ontology Structure

- Must support modular design with clear separation of concerns across specialized modules
- Must maintain compatibility with UCO (Unified Cyber Ontology)
- Must support versioning and backward compatibility
- Must include comprehensive SHACL validation rules
- Must provide JSON-LD context for developer integration
- Must support athletic coaching exploitation and sports authority abuse patterns
- Must implement gUFO foundational ontology patterns for enhanced semantics
- Must provide anti-rigid modeling for phases and roles
- Must distinguish between Events (actions) and Situations (states)
- Must support temporal constraints and validation
- Anchor domain concepts to appropriate semantic spine branches such as `cac-core:Phase`, `cac-core:Role`, `cac-core:Event` and `cac-core:Artifact`.

### 2. Data Representation

The model should cover the following areas.

- Hotline reports and their lifecycle
- Evidence items (images, videos, URLs)
- Investigation workflows
- Cross-border information sharing
- Automated reporting systems
- Classification schemes
- Status tracking
- Athletic coaching exploitation patterns
- Physical training coercion mechanisms
- Team dynamics and authority abuse
- Educational institution vulnerabilities
- Parent network discovery patterns
- Investigation phases as anti-rigid sortals with temporal constraints
- Contextual role assignments with temporal boundaries, including non-culpable participation under coercion
- Investigation lifecycle with suspension/resumption patterns
- Multi-jurisdiction coordination scenarios
- Performance metrics and efficiency tracking
- [Missing-child response](missing-child.md), including decision records, investigative leads and explicit negative search results
- [Analytic claims and communication review](analytic-claims.md), with distinct propositions and supporting evidence
- [Safeguarding](safeguarding.md), including non-charging instruments and prevention audiences

### 3. Interoperability

- Must support export to CASE (Cyber-investigation Analysis Standard Expression)
- Must provide clear mapping to existing standards
- Must support multiple serialization formats (Turtle, JSON-LD, RDF/XML)
- Must include validation tools for data quality
- Must integrate with educational and athletic institution systems
- Must maintain backward compatibility with existing CAC ontologies to the extent possible after version 2.1.0
- Keep term namespaces stable across module versions and document changes that affect previously accepted data
- Must provide equivalence mappings between original and gUFO-enhanced classes
- Must support parallel operation of original and enhanced models

### 4. Security and privacy requirements for consuming systems

Applications must support anonymous reporting where applicable, minimize sensitive data, protect records, log authorized access and control disclosure. A deployment that uses Traffic Light Protocol (TLP) markings must define how markings, missing values and related records affect access and export. Review the complete exchange under the applicable sharing policy.

The ontology provides no automatic TLP assignment or access-control service. The [sample open reports query](../example_SPARQL_queries/find_open_reports.rq) filters directly marked reports. A query returning a record does not authorize its release.

### 5. Developer Experience

- Must provide clear documentation
- Must include example data
- Must offer testing tools
- Must support common development environments
- Must provide validation tools
- Must include athletic exploitation usage examples
- Must provide comprehensive gUFO integration examples
- Must include AI/ML integration frameworks
- Must support advanced analytics and pattern recognition

## Technical Requirements

### 1. Ontology Components

- Core CAC ontology
- Hotline operations ontology
- Investigation workflow ontology
- Athletic exploitation ontology
- Regional extensions (e.g., NCMEC)
- Validation shapes
- Example data sets
- gUFO bridge module for foundational alignment (`cacontology-bridge-gufo.ttl`)
- Temporal framework for investigation lifecycle (`cacontology-temporal.ttl`)
- Integration strategy across all modules (`cacontology-integration-patterns.ttl`)
- Advanced analytics query library (`example_SPARQL_queries/gufo-enhanced-analytics.rq`)

### 2. Supporting technologies

Use Python 3.13 or 3.14, [pinned dependencies](../testing/requirements.txt), RDFLib and pySHACL for release validation. Run `python testing/validate_release.py`. The [validation guide](validation.md) defines the workflow. Docker, Fuseki, ROBOT, model runtimes and visualization tools are separate deployment choices.

### 3. Integration requirements for consuming applications

The following are targets for applications built on this vocabulary. The repository distributes ontology artifacts and validation tools.

- Must support SPARQL queries
- Must provide REST API endpoints
- Must support bulk data operations
- Must include error handling
- Must support logging and monitoring
- Must integrate with educational institution systems
- Must support gUFO-enhanced SPARQL queries for advanced analytics
- Must provide AI/ML model integration capabilities
- Must support investigation efficiency prediction and risk assessment

## Quality Requirements

### 1. Release validation

- Require syntax checks and reference resolution across shipped schemas, shapes, data, contexts and queries in the supported namespaces.
- Reject references that do not match the expected kind of term. Compare external terms with the pinned sources.
- Check that a shape targets the intended class and accepts unrelated data. Use positive and negative examples to exercise constraints and preserve the original failure as a regression test.
- Keep analytical propositions, interpretations, citations and uncertainty distinguishable. Review evidence and source quality separately from automated checks.
- Exercise applicable domain profiles and cross-module interactions. Record any limitations and remaining work.

### 2. Performance

The following historical targets apply to consumer deployments. They require separate benchmarks and do not describe measured performance in v3.2.0.

- Evaluate a 500 ms target on five million triples with a 16 GB Fuseki heap. Record the precise workload. The current [open reports query](../example_SPARQL_queries/find_open_reports.rq) has a 100-result limit, filters direct markings and groups by report, status and creation time. An unrestricted workload needs its own benchmark.
- Must support large datasets (up to 100 M triples)
- Must handle 10 k new reports per day
- Must provide efficient querying
- Must handle concurrent operations
- Must support batch processing
- Must maintain reasonable response times
- Must efficiently process athletic coaching cases with complex team dynamics
- gUFO-enhanced queries MUST complete within 2x baseline performance
- Role conflict detection MUST complete in ≤ 100 ms for 1000 persons
- Phase validation MUST complete in ≤ 50 ms per investigation
- AI model inference MUST complete in ≤ 200 ms per investigation

### 3. Consumer reliability targets

- Must maintain data integrity
- Must support backup and recovery
- Must handle errors gracefully
- Must provide status monitoring
- Must support audit logging
- Must prevent data corruption from role conflicts
- Must maintain temporal consistency across investigation lifecycle
- Must provide rollback capabilities for failed gUFO validations

## Future Requirements

### 1. Extensibility

- Must support new evidence types
- Must accommodate new workflows
- Must allow for regional variations
- Must support new classification schemes
- Must enable custom extensions
- Must support emerging athletic exploitation patterns
- Must support additional gUFO patterns (Quality, Mode, etc.)
- Must enable custom temporal patterns and constraints
- Must support domain-specific role hierarchies

### 2. Integration

- Must support new data sources
- Must enable new analysis tools
- Must accommodate new reporting systems
- Must support new visualization tools
- Must enable new export formats
- Must integrate with athletic organization systems
- Must support federated gUFO reasoning across jurisdictions
- Must enable real-time investigation analytics
- Must support predictive modeling and risk assessment

## Historical success criteria

The following are evaluation goals. Tool compatibility needs an integration test for each version. Percentage targets require a defined baseline, representative dataset and documented measurement method. This release makes no claim to have achieved these results.

1. Successful integration with existing systems
2. Positive feedback from user community
3. Successful validation of example data
4. Clear documentation and examples
5. Efficient processing of large datasets
6. Successful cross-border data sharing
7. Effective support for investigations
8. Reliable operation in production
9. At least three external tools (Autopsy, Griffeye, PhotoDNA Service) ingest JSON-LD without modification
   - Adapters may be used if they require no ontology changes.
10. Successful modeling of athletic coaching exploitation cases
11. Effective parent network discovery and institutional coordination
12. gUFO integration achieves >60% improvement in semantic precision
13. Role conflict prevention prevents >95% of modeling errors
14. Temporal framework reduces investigation duration by >20%
15. AI analytics provide actionable insights in >80% of cases

## Support Requirements

- Documentation updates
- User support
- Bug fixes
- Feature requests
- Training materials
- Example updates
- Validation rule updates
- Athletic exploitation case studies
- gUFO integration training and workshops
- AI/ML model maintenance and updates
- Advanced analytics query optimization
- Cross-jurisdictional deployment support

## License

This project is licensed under the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0).
