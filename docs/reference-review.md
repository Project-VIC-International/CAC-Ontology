# Vocabulary reference review for v3.2.0

This migration note covers [#67](https://github.com/Project-VIC-International/CAC-Ontology/issues/67) and [#68](https://github.com/Project-VIC-International/CAC-Ontology/issues/68). See the [SHACL review](shacl-review.md) for changes to rule execution and the [architecture](architecture.md) for the superclass paths.

## How to migrate

- Replace the former UCO crime superclass on the two offense classes with `uco-action:Action`. Keep their CAC exploitation event alignment. Use CAC victim and offender roles, which inherit `uco-role:Role`. A reporter does not automatically become the subject of an investigation. Digital evidence uses `cac-core:Artifact`, and capabilities of a service use `cacontology:DigitalServiceFeature`.
- Use `uco-action:instrument` for tools and `uco-action:object` for the item handled. Record acquisition and transfer using `forensics:custodyReason` values `collection` and `transfer`. The UCO action timestamps are `xsd:dateTime`. The separate gUFO begin timestamp uses `xsd:dateTimeStamp`. The inter-step checks compare distinct custody actions linked by the same item and recipient-to-sender handoff. Record the item on **each** step. The one-hour gap rule is a review threshold in this profile. It cannot determine evidentiary admissibility.
- Use `uco-core:objectCreatedTime` for creation and `uco-observable:sizeInBytes` for integer byte counts. Use `uco-location:locality` and `uco-location:region` for addresses. The registry profile uses the physical evidence module's vehicle make, model, year and plate properties. The asset forfeiture module defines `propertyOwner`.
- A preliminary stranger abduction record can omit unknown details. When supplied, the event and report timestamps are checked for order. Use the [missing-child module](missing-child.md) for the response timeline, alerts, leads and searches. A previous shape-only alert or search identifier cannot establish that an alert was issued or that a search took place.
- Preserve the source records when migrating. A property formerly present only in a shape has no guaranteed equivalent. Where a term is absent, review its meaning and propose a definition with its intended domain, range, provenance and positive and negative examples before adding it to an interoperable graph.

## Review decisions

Retain constraints for concrete, interpretable observations such as a custody reason, image verification result, evidence number or reported event time. Define the corresponding properties in the vocabulary. Reuse an existing concept where the meaning matches. For example, the task force target now uses the existing `ICACtaskForce` spelling. The educational investigation target points at the same investigation class used by the evidence relationships.

Retire requirements based on undeclared organizational structures, scoring schemes or speculative relationships when the vocabulary provides no defensible interpretation. This includes rules mandating a particular staffing level for a search, invented financial order types, and rules assigning a success score to an operation. A retired requirement no longer rejects otherwise conforming data. Adopters who implemented a local profile around an old identifier should retain those checks separately until they have reviewed the mapping.

## Comparison with the reported baseline

Each source link opens the pre-release module at commit [93de063](https://github.com/Project-VIC-International/CAC-Ontology/commit/93de063951b758dd68a27611638c177fcf910eab). For each file, count distinct direct CAC IRIs in `sh:path` and `sh:targetClass` absent as subjects from all non-shapes ontology files at that revision. **Kept** counts those same IRIs still used in that position and now declared as properties or classes. The balance was replaced or removed. This reproduces the issue's original counting convention. The release checker also covers nested paths, class constraints, the type of each declaration and external namespaces.

The last two columns count named node and property shapes from that baseline with an affected target or path whose shape IRI is no longer used in the same file. A single target may have several shapes. Renames are included. Inline property constraints and other rule changes are excluded from these two counts.

| Source | Paths | Paths kept | Targets | Targets kept | Node shapes retired or renamed | Property shapes retired or renamed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [ai-csam](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-ai-csam-shapes.ttl) | 3 | 3 | 0 | 0 | 0 | 0 |
| [asset-forfeiture](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-asset-forfeiture-shapes.ttl) | 1 | 1 | 0 | 0 | 0 | 0 |
| [athletic-exploitation](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-athletic-exploitation-shapes.ttl) | 10 | 10 | 0 | 0 | 0 | 0 |
| [core](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-core-shapes.ttl) | 4 | 4 | 1 | 0 | 1 | 0 |
| [custodial](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-custodial-shapes.ttl) | 23 | 12 | 4 | 0 | 4 | 3 |
| [educational-exploitation](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-educational-exploitation-shapes.ttl) | 23 | 18 | 4 | 0 | 1 | 0 |
| [forensics](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-forensics-shapes.ttl) | 24 | 23 | 1 | 0 | 1 | 0 |
| [grooming](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-grooming-shapes.ttl) | 37 | 8 | 5 | 1 | 5 | 4 |
| [international](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-international-shapes.ttl) | 8 | 0 | 7 | 1 | 9 | 0 |
| [legal-outcomes](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-legal-outcomes-shapes.ttl) | 44 | 3 | 9 | 0 | 14 | 6 |
| [multi-jurisdiction](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-multi-jurisdiction-shapes.ttl) | 63 | 11 | 6 | 0 | 6 | 6 |
| [partnerships](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-partnerships-shapes.ttl) | 41 | 11 | 2 | 0 | 3 | 0 |
| [physical-evidence](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-physical-evidence-shapes.ttl) | 6 | 6 | 0 | 0 | 0 | 0 |
| [platforms](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-platforms-shapes.ttl) | 9 | 9 | 0 | 0 | 0 | 0 |
| [production](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-production-shapes.ttl) | 23 | 10 | 5 | 0 | 6 | 4 |
| [sextortion](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-sextortion-shapes.ttl) | 35 | 13 | 6 | 0 | 8 | 6 |
| [specialized-units](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-specialized-units-shapes.ttl) | 26 | 4 | 18 | 0 | 22 | 0 |
| [stranger-abduction](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-stranger-abduction-shapes.ttl) | 60 | 6 | 12 | 0 | 17 | 7 |
| [tactical](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-tactical-shapes.ttl) | 61 | 14 | 9 | 0 | 12 | 7 |
| [taskforce](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-taskforce-shapes.ttl) | 39 | 12 | 7 | 0 | 11 | 4 |
| [training](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-training-shapes.ttl) | 0 | 0 | 8 | 6 | 2 | 0 |
| [undercover](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-undercover-shapes.ttl) | 50 | 11 | 8 | 0 | 9 | 6 |
| [victim-impact](https://github.com/Project-VIC-International/CAC-Ontology/blob/93de063951b758dd68a27611638c177fcf910eab/ontology/cacontology-victim-impact-shapes.ttl) | 31 | 14 | 3 | 0 | 3 | 3 |
| **Total** | **621** | **203** | **115** | **8** | **134** | **56** |

## Retired and renamed shapes by source module

### core

Node shapes with unsupported targets included `InvestigationActiveSituationShape`.

### custodial

Node shapes with unsupported targets included `AuthorityPositionShape`, `AuthorizationProcessShape`, `NeighborRelationshipShape`, `ResidentialProximityAccessShape`.

Property shapes with unsupported paths included `RequiresAuthorizationShape`, `ResultsInSupervisionFailureShape`, `SubjectToBackgroundCheckShape`.

### educational-exploitation

Node shapes with unsupported targets included `EvidenceObjectGUFOShape`.

### forensics

Node shapes with unsupported targets included `ForensicInvestigationCompositionShape`.

### grooming

Node shapes with unsupported targets included `BoundaryTestingProgressionBusinessRule`, `BoundaryTestingShape`, `CommunicationTacticsShape`, `EmotionalVulnerabilityShape`, `SocialVulnerabilityShape`.

Property shapes with unsupported paths included `ExploitsVulnerabilityShape`, `FollowsPatternShape`, `LeadsToMeetingShape`, `UsesCommunicationShape`.

### international

Node shapes with unsupported targets included `ACCCEIntegrationShape`, `DistanceChildAbuseShape`, `InstructedAbuseOperationShape`, `LiveStreamingInvestigationCapabilityBusinessRule`, `LiveStreamingInvestigationShape`, `NCMECReportingShape`, `OverseasVictimCoordinationShape`, `SpecializedOperationValidationShape`, `TemporalValidationShape`.

### legal-outcomes

Node shapes with unsupported targets included `CriminalFineShape`, `DataQualityShape`, `EnhancementFactorShape`, `FelonyChargeShape`, `ImprisonmentSentenceShape`, `LegalChargeShape`, `PaymentDeadlineValidationShape`, `RestitutionOrderShape`, `RestitutionValidationShape`, `SentenceDurationValidationShape`, `SentencingCrossReferenceShape`, `SentencingGuidelinesShape`, `SentencingOutcomeShape`, `TreatmentOrderShape`.

Property shapes with unsupported paths included `AppliesEnhancementShape`, `FollowsGuidelinesShape`, `IncludesFineShape`, `IncludesRestitutionShape`, `RequiresTreatmentShape`, `ResultsFromChargeShape`.

### multi-jurisdiction

Node shapes with unsupported targets included `CommunicationProtocolShape`, `FederalStateCooperationShape`, `IntelligenceSharingShape`, `JurisdictionCoordinationShape`, `LegalCoordinationShape`, `PersonnelSharingShape`.

Property shapes with unsupported paths included `CoordinatesWithShape`, `InvolvesJurisdictionShape`, `RequiresLegalCoordinationShape`, `SharesInformationShape`, `SharesResourcesShape`, `UsesCommunicationProtocolShape`.

### partnerships

Node shapes with unsupported targets included `NationalInitiativeDataQualityShape`, `NationalInitiativeProgramShape`, `ProjectSafeChildhoodCaseShape`.

### production

Node shapes with unsupported targets included `ExtendedOperationValidationShape`, `ExtendedProductionOperationShape`, `FacilitatorShape`, `ImagePostProcessingShape`, `PrimaryProducerShape`, `TextOverlayShape`.

Property shapes with unsupported paths included `FacilitatesProductionShape`, `ModifiesImagesShape`, `OverlaysTextShape`, `ProducesContentShape`.

### sextortion

Node shapes with unsupported targets included `AgeDeceptionShape`, `AgeDeceptionValidationShape`, `EscalationPatternShape`, `ExtortionTacticsShape`, `FinancialDemandValidationShape`, `FinancialSextortionShape`, `InternationalCoordinationShape`, `ResistanceResponseShape`.

Property shapes with unsupported paths included `FollowsEscalationPatternShape`, `InvolvesAgeDeceptionShape`, `RequiresInternationalCoordinationShape`, `TargetsVictimShape`, `TriggersVictimResponseShape`, `UsesExtortionTacticsShape`.

### specialized-units

Node shapes with unsupported targets included `AffiliateEngagementMetricsShape`, `AffiliateJointOperationShape`, `AffiliateNetworkCoordinationShape`, `AffiliateOrganizationValidationShape`, `AffiliatePerformanceAssessmentShape`, `AffiliateResourceAllocationShape`, `AffiliateResourceLibraryShape`, `ChildRescueUnitShape`, `CommunityOutreachProgramShape`, `DataQualityShape`, `EmergencyResponseCoordinationShape`, `HighVolumeOperationsUnitShape`, `ICACAffiliateOrganizationShape`, `InterAffiliateResourceSharingShape`, `OngoingAbuseInvestigationShape`, `ProfessionalTrainingEventShape`, `RapidResponseTeamShape`, `SafetyEducationEventShape`, `SeasonalCyberTipPatternShape`, `SeasonalOperationsUnitShape`, `SeasonalTimingValidationShape`, `TemporalValidationShape`.

### stranger-abduction

Node shapes with unsupported targets included `AbductionMethodShape`, `AbductorProfileShape`, `AlertCriteriaShape`, `AmberAlertShape`, `AmberAlertTimingShape`, `AmberAlertValidationShape`, `BehavioralProfileShape`, `GroundSearchShape`, `OpportunisticAbductionShape`, `PredatoryAbductionShape`, `RecoveryTimingShape`, `RescueOperationShape`, `SearchEffectivenessShape`, `SearchOperationShape`, `SearchTimingShape`, `VehicleAbductionShape`, `VictimRecoveryShape`.

Property shapes with unsupported paths included `ActivatesAlertShape`, `InvolvesAbductorShape`, `MeetsAlertCriteriaShape`, `RequiresRescueShape`, `ResultsInRecoveryShape`, `TriggersSearchShape`, `UsesMethodShape`.

### tactical

Node shapes with unsupported targets included `BriefingTimingShape`, `ElectronicSurveillanceShape`, `OperationBriefingShape`, `PostOperationReportShape`, `RiskAssessmentValidationShape`, `SearchWarrantOperationShape`, `SurveillanceOperationShape`, `SwatTeamShape`, `TacticalExecutionShape`, `TacticalPlanShape`, `TacticalTeamShape`, `TeamCertificationShape`.

Property shapes with unsupported paths included `ExecutedByTeamShape`, `FollowsPlanShape`, `GeneratesReportShape`, `IncludesBriefingShape`, `IncludesSurveillanceShape`, `ResultsInExecutionShape`, `UsesEquipmentShape`.

### taskforce

Node shapes with unsupported targets included `CertificationShape`, `CertificationValidityShape`, `DataQualityShape`, `EstablishmentDateValidationShape`, `IcacTaskForceShape`, `PerformanceMetricsShape`, `PersonnelAllocationShape`, `ResourceAllocationShape`, `TaskForceCrossReferenceShape`, `TaskForceShape`, `TrainingProgramShape`.

Property shapes with unsupported paths included `AllocatesResourcesShape`, `ConductsOperationShape`, `HoldsCertificationShape`, `ReportsMetricsShape`.

### training

Node shapes with unsupported targets included `CapacityImpactShape`, `CommunityEngagementMetricsShape`.

### undercover

Node shapes with unsupported targets included `CovertRecordingShape`, `DigitalIdentityShape`, `OnlineUndercoverOperationShape`, `OperationMonitoringShape`, `OperationPlanShape`, `OperationTerminationShape`, `PlanApprovalValidationShape`, `RiskAssessmentShape`, `SafetyProtocolShape`.

Property shapes with unsupported paths included `CollectsEvidenceShape`, `FollowsPlanShape`, `ImplementsMonitoringShape`, `ImplementsSafetyShape`, `ResultsInTerminationShape`, `UsesIdentityShape`.

### victim-impact

Node shapes with unsupported targets included `ResilienceFactorShape`, `SupportServiceShape`, `TreatmentOutcomeShape`.

Property shapes with unsupported paths included `ResultsInOutcomeShape`, `SupportsRecoveryShape`, `UtilizesResilienceShape`.
