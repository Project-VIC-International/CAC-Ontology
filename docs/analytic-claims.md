# Analytic claims and communication review

In the [synthetic Turtle example](../examples_knowledge_graphs/analytic-claims.ttl) a workstation contains a model file. An inventory supports that finding, but the only execution record belongs to a remote service. A separate session record identifies an account. The human operator remains unknown. The [JSON-LD example](../examples_knowledge_graphs/analytic-claims.jsonld) contains the same triples.

The [claims module](../ontology/cacontology-claims.ttl) addresses [#52](https://github.com/Project-VIC-International/CAC-Ontology/issues/52). The [communications module](../ontology/cacontology-communications.ttl) covers [message screening](https://github.com/Project-VIC-International/CAC-Ontology/issues/53), [interpreted language](https://github.com/Project-VIC-International/CAC-Ontology/issues/54) and [trade solicitation](https://github.com/Project-VIC-International/CAC-Ontology/issues/55). These proposals establish the modeling requirements. The example makes no claims about an actual case, service or lexicon.

## Recording a proposition

Give each proposition in each run a distinct IRI. Use `cl:AnalyticClaim` with `cl:` bound to `https://cacontology.projectvic.org/claims#`. It specializes [UCO AnalyticResult](https://github.com/ucoProject/UCO/blob/1.5.0/ontology/uco/analysis/analysis.ttl) and [CAC AssessmentResult](../ontology/cacontology-core-spine.ttl). Keep the report file separately identifiable. A new analysis of the same bytes gets its own run, provenance record and findings.

1. Place the proposition in `uco-core:statement`. Link `cac-core:assesses` to the subject and `cac-core:usesMethod` to the method or scope-review procedure.
2. Record one `cl:claimKind` and one `cl:claimState`. Keep `cl:uncertainty` even for supported findings. Only use `cac-core:hasConfidence` when a score is available, as a decimal in [0, 1].
3. Cite independent, typed sources with `cl:supportingEvidence` and `cl:contradictingEvidence`. If different passages in the same report disagree, cite separate pointers. Keep each source and explain the conflict.
4. Link `uco-analysis:originatingAnalysis` to an analysis. Its `uco-action:result` must include a [CASE ProvenanceRecord](https://github.com/casework/CASE/blob/1.5.0/ontology/investigation/investigation.ttl) whose `uco-core:object` includes this claim. Include the producing action, runs, grouped artifacts and supporting observations where available.

| State | Interpretation |
| --- | --- |
| `supported` | At least one affirmative source supports the proposition in scope. Contradictory sources may remain. |
| `not_supported` | Examination found insufficient support. This alone does not establish the opposite proposition. |
| `inconclusive` | Available observations do not resolve the question. Explain uncertainty or conflicting evidence. |
| `not_examined` | Record why examination was out of scope. Supply no score or evidentiary assessment. |

## Mapping media analysis

The [media query](../example_SPARQL_queries/analytic-claims.rq) returns individual propositions, their basis, and any contrary sources. Multiple evidence items or attribution channels can produce multiple rows for a claim. The test data associates two assessments with the same derivative. The first analyzer flags synthetic pixels. The examiner cannot conclude that the entire image was synthesized.

| Question and `claimKind` | What to record |
| --- | --- |
| Is the file authentic, altered or synthesized? `media_assessment` | Assess the precise media object. Preserve the reported verdict wording, confidence, limitations and linked report. |
| Which family or service might have generated it? `generator_hypothesis` | Put the proposed family or service label in `cl:generatorCandidate`. A generator hypothesis needs its own source and disposition. |
| Was a component recovered? `artifact_recovery` | Link `cl:recoveredGenerator` to a `cl:RecoveredGeneratorArtifact` with `cl:artifactKind` of application, model, adapter, workflow or configuration. Preserve the recovered object's original hashes and custody. |
| Could the environment run it? `capability` | Assess the host or service against the documented inventory, settings and runtime requirements. |
| Did execution occur? `historical_execution` | Cite task logs, a service response or other execution evidence. A cloud job can be supported without any local generator. Record an actor separately. |
| How was a derivative made? `derivation` | Assess the putative derivative. Use `cl:sourceIngredient` for each distinct input, including ordinary photographs. The qualifying claim state applies to the proposed connection. |
| What can be attributed? `actor_attribution` | Assess the session or activity. Use `cl:candidateActor` for the candidate account, service or identity, and `cl:attributionBasis` for each relevant OS, application, account, session or remote-service channel. Require separate evidence for a person. |
| What does the evidence establish about intent? `intent_context` | Cite independent contextual evidence and competing explanations. A detector score alone cannot establish intent. |
| What did the examiner reproduce? `reconstruction` | Assess a distinct `cl:ExaminerReconstructionAction`, a CAC investigative action. Record UCO action performer, input object, instrument, environment, result and `cl:reconstructionConditions`. Preserve the output separately from the historical evidence. |

### Migration and contracts

The [VICTrace model](https://github.com/Project-VIC-International/VICTrace/blob/main/victrace/crates/victrace-datamodel/src/icac/csam_provenance.rs) and [Analyzer API](https://github.com/Project-VIC-International/media-authentication/blob/main/docs/reference/api.md) use different levels of detail. Preserve the source records while adopting these mappings.

| Existing field or record | CAC 3.2.0 mapping |
| --- | --- |
| VICTrace `FileHashes.sha256` and Analyzer `evidence_id` | Treat the SHA-256 as a digest of media bytes in a UCO ContentDataFacet. Retain the collection-specific evidence ID and exact-match decision separately. Neither field identifies an analysis run. |
| Analyzer `job_id`, run identifier and report | Assign separate IRIs for job, actual analysis, report artifact and CASE provenance. Keep queued, running, failed, unavailable and unknown lifecycle states in their source contract. An outage cannot be interpreted as a negative verdict. |
| Detector `model_id`, `model_sha256`, version, settings | Link the analysis via `uco-action:instrument` to `cacontology-detection:MachineLearningDetectionTool`. Use `cl:detectorModelID`, `cl:detectorModelSHA256` and detection `modelVersion` there. Link a run-specific configuration artifact via `cl:detectorConfiguration`. Use [UCO content and hash facets](https://github.com/ucoProject/UCO/blob/1.5.0/ontology/uco/observable/observable.ttl) for files. |
| `VicMediaAuthenticationSummary.verdict`, `confidence`, `report_ref` | Preserve the exact verdict in the media proposition and the score when present. Resolve the report reference as evidence. Map an inconclusive verdict to `inconclusive`. Assess support for each substantive verdict independently. Retain calibration, reasons, rule IDs, component results, skip/error details, review history, timeline and bundle verification in the linked producer records. |
| `AiGenerationOrigin.model_identification`, AI `ModelIdentification`, `aiModelUsed` and `basedOnModel` | Review the original [AI-CSAM](../ontology/cacontology-ai-csam.ttl), [production](../ontology/cacontology-production.ttl) and [forensic action](../ontology/cacontology-forensics.ttl) evidence. Preserve a documented identification action. Use a qualified hypothesis when only a candidate is known. Remove detector-derived generator assertions from the migrated view, preserve their source for audit and request review when origin is unclear. Never populate a recovered model from a detector identifier. |

The [claim shapes](../ontology/cacontology-claims-shapes.ttl) reject detector metadata on recovered artifacts, reuse of the analytic tool IRI, explicit same-as aliases and detector configuration reuse. A validator cannot detect an arbitrary value copied under an unrelated predicate or establish the accuracy of the source. Review the original export and acquisition record.

The integration work tracked in [VICTrace #644](https://github.com/Project-VIC-International/VICTrace/issues/644) remains with each consumer. [SDK #14](https://github.com/Project-VIC-International/Project-VIC-CASE-UCO-SDK/issues/14) should round-trip all claim states and reject role collisions. [Analyzer #284](https://github.com/Project-VIC-International/media-authentication/issues/284) should retain complete run and report identity. [Orchestrator #57](https://github.com/Project-VIC-International/Project-VIC-Ecosystem-Orchestrator/issues/57) should carry correlation and lifecycle. [CMS #78](https://github.com/Project-VIC-International/Case-Management-System/issues/78) should preserve versions, sources and review history. VICTrace and [SuperGUI #32](https://github.com/Project-VIC-International/Project-VIC-Ecosystem-SuperGUI/issues/32) should display evidence, competing findings and reconstruction outputs separately to authorized reviewers. [Installer #116](https://github.com/Project-VIC-International/Project-VIC-Ecosystem-Installer/issues/116) tracks deployment. Generic model identity and assertion state are candidates for UCO. A cross-domain reconstruction profile belongs with CASE.

## Communications

Use `c:` for `https://cacontology.projectvic.org/communications#`. Load the [communications shapes](../ontology/cacontology-communications-shapes.ttl) with claims, detection, synthesis and spine shapes. Include explicit parent types for validation without inference, as in the example.

- [Detection and review](../example_SPARQL_queries/communication-findings.rq) uses `c:CommunicationDetectionResult`, a detection result and `communication` claim. The originating action holds `detectedContent`, the threshold and instrument. Each assessed message must match a `c:evidenceQuote` pointer. `c:signalsConcept` cites a declared class IRI without asserting that behavior. Keep triage tier and rationale separate from review. A manual action uses the finding as its UCO object and stores the reviewer's identity, decision and reason for rejection. Preserve the original high score when review disagrees.
- [Coded language](../example_SPARQL_queries/coded-language.rq) uses one `c:CodedLanguageUse` per attributed reading, a `coded_language` claim. An agency may link a reviewed, versioned `c:CodedLanguageLexiconEntry` with possible and benign readings, reviewer and language. The entry is an artifact. A reading is an assessment. An omitted entry means no entry was recorded. Consult the analysis instrument and performer before describing the assessment as model-only.
- [Trade solicitations](../example_SPARQL_queries/trade-solicitations.rq) use a single message artifact class with one or more directions. An actual request, offer, advertisement or proposed exchange can exist without a known identity or attachment. Record only established identities. Preserve account addresses on UCO MessageFacet separately. Distinguish mentions from attachments. Do not classify an unconfirmed automated lead as an established solicitation.

Reuse [synthesis text evidence pointers](../ontology/cacontology-synthesis.ttl) with original script, language tag, line or page range, and exact quote hash. Optional offsets are zero-based Unicode code points, with the end excluded. The example checks a multibyte character and SHA-256 of verbatim UTF-8, without trimming or normalization. If the message body is withheld, compare the quote to the authorized original before relying on it. Restrict source text and do not publish sensitive excerpts.

Run `python -m unittest discover -s testing -p test_analytic_claims.py -v` from the repository root. The suite checks the two serializations, pinned CASE/UCO shapes, competency query results, and mutations covering missing provenance, detector reuse, fabricated offsets, inconsistent hashes, absent reviews and invalid directions.
