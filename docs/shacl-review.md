# SHACL review and migration for 3.2.0

## Running the checks

Run these from the repository root after installing the validation dependencies.

```sh
python -m unittest testing.test_cross_module_shapes testing.test_maintenance_regressions
python -m unittest testing.test_all_shapes_sparql_syntax testing.test_shacl_sparql_prefixes testing.test_sparql_rules
```

The first group checks the combined modules on fictional individuals. It also checks the seven detection queries repaired in [#48](https://github.com/Project-VIC-International/CAC-Ontology/pull/48). The second group compiles each embedded operation with its own prefix declarations, checks the combined shapes graph against Meta-SHACL and executes the rules and constraints in pySHACL. The runtime probe adds synthetic focus nodes to a disposable shapes graph. It expects validation results for these intentionally incomplete nodes. A processor failure is a test failure. Fixtures with known good and bad data separately check the meaning of results.

For a new constraint, add a conforming example and a deliberately invalid variant. Assert the focus node, path or source shape of the expected failure. Check the same examples with related modules loaded. For a new rule, show that the finding appears on the intended node and disappears on corrected input. Review each predicate against the ontology declaration, including its direction, domain and range. Compile-time checks cannot establish that a rule is appropriate for a case.

## Migration

- Supply `xsd:dateTimeStamp` values, including time zones, for the gUFO begin and end timestamp paths. The spine accepts both string and language-tagged labels.
- Validate the class hierarchy separately from individual case data. A statute individual carries its name. Its class supplies the legislative alignment. Role and phase instances do not need `rdfs:subClassOf` statements. The anti-rigidity checks now look for classes typed as rigid kinds while descending from role or phase classes.
- Put the classification on the hotline report. Link that report to the review with `hotline:triggersAction`. A review referencing two reports checks both. `hotline:hasCapability` records a nonempty description of an organization's operational capability. `hotline:hasParticipant` identifies an organization participating in multi-agency coordination.
- Run SHACL-AF expansion on a fresh copy. Retain that derived graph separately from the input and the SHACL validation report. Rebuild it from the original after corrections. Rules add data monotonically, so old annotations will remain if the previously expanded graph is reused.

## Reviewing diagnostics

[Issue #79](https://github.com/Project-VIC-International/CAC-Ontology/issues/79) identified 59 non-executable update rules. Of those, 32 now run as SPARQL `CONSTRUCT` queries. The remaining 27 are listed below. Retained rules write a string-valued annotation instead of assigning an error class to a person, organization or evidence item. An annotation requests review. It neither determines conformance nor establishes that the missing fact is false. Consult the module's `sh:message` for context and use the SHACL validation report for conformance.

The following query lists the findings in an expanded graph.

```sparql
PREFIX cac-core: <https://cacontology.projectvic.org/core#>
SELECT ?record ?code WHERE {
    ?record cac-core:validationFinding ?code .
}
ORDER BY ?record ?code
```

### Retained rules

| Source module | Shape | Diagnostic code |
| --- | --- | --- |
| ai-csam | `AIGeneratedCSAMShape` | `ai-csam.GenerationProcessError` |
| ai-csam | `SyntheticMediaCSAMShape` | `ai-csam.SyntheticContentError` |
| ai-csam | `AIContentGenerationShape` | `ai-csam.TemporalInconsistencyError` |
| ai-csam | `ModelTrainingShape` | `ai-csam.PhaseValidationError` |
| ai-csam | `AIContentDetectionShape` | `ai-csam.RoleValidationError` |
| ai-csam | `SyntheticMediaAnalysisShape` | `ai-csam.SpecialistQualificationError` |
| ai-csam | `ContentGenerationPhaseShape` | `ai-csam.PhaseSequenceError` |
| asset-forfeiture | `AssetForfeitureActionShape` | `asset-forfeiture.TemporalInconsistencyError` |
| asset-forfeiture | `PropertyRestraintActionShape` | `asset-forfeiture.PhaseTransitionError` |
| asset-forfeiture | `RestraintPhaseShape` | `asset-forfeiture.PhaseSequenceError` |
| asset-forfeiture | `LegalProceedingsPhaseShape` | `asset-forfeiture.CourtInvolvementError` |
| asset-forfeiture | `RecoveryPhaseShape` | `asset-forfeiture.LegalCompletionError` |
| asset-forfeiture | `MultiStateForfeitureShape` | `asset-forfeiture.JurisdictionalError` |
| asset-forfeiture | `JurisdictionalCoordinationShape` | `asset-forfeiture.CoordinationValidationError` |
| athletic-exploitation | `AthleticCoachingExploitationShape` | `athletic-exploitation.TemporalInconsistencyError` |
| athletic-exploitation | `DualCoachingRoleExploitationShape` | `athletic-exploitation.DualRoleValidationError` |
| athletic-exploitation | `AuthorityEstablishmentPhaseShape` | `athletic-exploitation.PhaseSequenceError` |
| case-management | `CaseWorkflowShape` | `case-management.TemporalInconsistencyError` |
| case-management | `ActiveInvestigationPhaseShape` | `case-management.PhaseSequenceError` |
| hotlines | `HotlineOrganizationShape` | `hotlines.OrganizationalError` |
| hotlines | `EvidenceItemShape` | `hotlines.TemporalInconsistencyError` |
| hotlines | `MediaEvidenceShape` | `hotlines.IntegrityError` |
| hotlines | `HotlineActionShape` | `hotlines.TemporalInconsistencyError` |
| hotlines | `ReportReviewActionShape` | `hotlines.QualificationError` |
| hotlines | `ForwardToLEActionShape` | `hotlines.CoordinationError` |
| hotlines | `HotlinePhaseShape` | `hotlines.PhaseSequenceError` |
| hotlines | `HashSubmissionActionShape` | `hotlines.HashIntegrityError` |
| hotlines | `MultiAgencyCoordinationShape` | `hotlines.CoordinationParticipantError` |
| hotlines | `LifecycleValidationShape` | `hotlines.LifecycleError` |
| hotlines | `LifecycleValidationShape` | `hotlines.PhaseSequenceError` |
| hotlines | `LifecycleValidationShape` | `hotlines.TemporalConsistencyError` |
| hotlines | `LifecycleValidationShape` | `hotlines.RoleAssignmentError` |

### Retired rules

A row applies to the affected rule. Other constraints on that shape can still apply. Reintroducing a rule requires a supported model, a traceable justification and positive and negative tests.

| Source module | Original shape | Reason for retirement |
| --- | --- | --- |
| ai-csam | `DeepfakeCSAMShape` | No declared original creation and manipulation time predicates. |
| ai-csam | `AICSAMInvestigationShape` | The investigation is an enduring entity. The event-to-situation relation does not apply. |
| ai-csam | `AIDetectionPhaseShape` | Rigidity is a class-level check. |
| ai-csam | `AIForensicAnalystShape` | No declared competency model. |
| ai-csam | `SyntheticMediaExaminerShape` | No declared competency model. |
| ai-csam | `AIContentInvestigationSituationShape` | No declared participant relationship for these situations. |
| ai-csam | `TechnicalAnalysisSituationShape` | No declared legal-specialist role or relationship. |
| ai-csam | `GUFODataQualityShape` | Explicit duplicate gUFO types cannot be required from instance-only graphs. |
| asset-forfeiture | `LegalProceedingsSituationShape` | Court type and counsel participation cannot be presumed for every jurisdiction. |
| athletic-exploitation | `TravelTeamExploitationShape` | No authority-level property on a coach role. The old rule also put a person property on an event. |
| athletic-exploitation | `TeamBasedExploitationShape` | The relation used runs from a participant to a different situation class. |
| athletic-exploitation | `AthleticFacilityExploitationShape` | Accessibility is not modeled, and is not a prerequisite to documenting a facility. |
| athletic-exploitation | `GroomingPhaseShape` | Rigidity is a class-level check. |
| athletic-exploitation | `PhysicalCoercionPhaseShape` | No declared training-coercion relationship. |
| athletic-exploitation | `ExploitationPhaseShape` | No phase completion status in this module. |
| athletic-exploitation | `DiscoveryPhaseShape` | No declared discovery-event relationship. |
| athletic-exploitation | `AthleticCoachRoleShape` | No declared competency model. |
| athletic-exploitation | `TravelTeamCoachRoleShape` | No declared travel-experience relationship. |
| athletic-exploitation | `HeadCoachRoleShape` | No declared competency model. |
| athletic-exploitation | `GUFODataQualityShape` | Explicit duplicate gUFO types cannot be required from instance-only graphs. |
| case-management | `CaseManagementShape` | The properties are checked by SHACL Core. No explicit gUFO type is required. |
| case-management | `CaseInitiationPhaseShape` | Rigidity is a class-level check. |
| case-management | `CaseManagerRoleShape` | No declared competency model. |
| case-management | `MultiJurisdictionalCaseManagementShape` | The old rule reversed the relationship and counted an undeclared jurisdictional class. |
| case-management | `GUFODataQualityShape` | Explicit duplicate gUFO types cannot be required from instance-only graphs. |
| hotlines | `ReporterRoleShape` | The required role assignment timestamp is already checked. No role end is required. |
| hotlines | `SpecialistRoleShape` | No declared competency model. |

### Other invalid rule forms

The extremist-enterprises module used an unsupported `sh:consequence` form in three places. SHACL Core now expresses the conditional hierarchy and membership requirements. The third rule conflated identity-correlation accuracy with evidence quality. These properties describe different subjects. The module validates the score on the analysis and the evidence-quality description on the operation independently.
