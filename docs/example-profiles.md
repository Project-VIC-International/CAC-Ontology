# Example conformance in v3.2.0

Counts below include unreleased changes atop v3.2.0. Of 73 example files, **30 conform** to the combined CAC shapes on explicit data and **43 are partial**. The 43 partial records produce 415 violations, including 299 missing required values. Other findings include missing types, controlled values and cross-record conditions. Some constraints require more information than the source records contain. Every example passes the separate declaration and data-value checks.

Use a conforming example when testing an importer. Partial records are preserved at their original paths for traceability. They are unsuitable as conformance fixtures. The [finding inventory](../testing/partial-examples.json) identifies the file, focus node, shape, path, constraint and count. It contains no exemptions for undefined terms. CI rejects a changed finding set and any new nonconforming file.

[Migration decisions](example-migration.md) explain how unsupported terms were handled. See the [release checks](validation.md) for inference and severity settings.

| Example | Profile | Violations |
| --- | --- | ---: |
| [764-network-extremist-enterprise-example.ttl](../examples_knowledge_graphs/764-network-extremist-enterprise-example.ttl) | Partial | 7 |
| [analytic-claims.jsonld](../examples_knowledge_graphs/analytic-claims.jsonld) | Conforming | 0 |
| [analytic-claims.ttl](../examples_knowledge_graphs/analytic-claims.ttl) | Conforming | 0 |
| [arkansas-operation-cyber-highway-safety-check-example.ttl](../examples_knowledge_graphs/arkansas-operation-cyber-highway-safety-check-example.ttl) | Partial | 4 |
| [bbc-dark-web-agent-brick-clue-rescue-girl-example.ttl](../examples_knowledge_graphs/bbc-dark-web-agent-brick-clue-rescue-girl-example.ttl) | Conforming | 0 |
| [bbc-dark-web-agent-brick-clue-rescue-girl-skeleton.ttl](../examples_knowledge_graphs/bbc-dark-web-agent-brick-clue-rescue-girl-skeleton.ttl) | Conforming | 0 |
| [brooklyn-fiesco-november-2024-example.ttl](../examples_knowledge_graphs/brooklyn-fiesco-november-2024-example.ttl) | Conforming | 0 |
| [brooklyn-lee-december-2024-example.ttl](../examples_knowledge_graphs/brooklyn-lee-december-2024-example.ttl) | Partial | 3 |
| [brooklyn-morton-october-2024-example.ttl](../examples_knowledge_graphs/brooklyn-morton-october-2024-example.ttl) | Partial | 1 |
| [brooklyn-teacher-march-2025-example.ttl](../examples_knowledge_graphs/brooklyn-teacher-march-2025-example.ttl) | Partial | 1 |
| [brooklyn-trafficking-april-2025-example.ttl](../examples_knowledge_graphs/brooklyn-trafficking-april-2025-example.ttl) | Partial | 1 |
| [brooklyn-trafficking-ring-example.ttl](../examples_knowledge_graphs/brooklyn-trafficking-ring-example.ttl) | Partial | 2 |
| [buffalo-vermont-case-example.ttl](../examples_knowledge_graphs/buffalo-vermont-case-example.ttl) | Partial | 1 |
| [bushwick-case-example.ttl](../examples_knowledge_graphs/bushwick-case-example.ttl) | Partial | 18 |
| [caselinker-account-replacement-example.ttl](../examples_knowledge_graphs/caselinker-account-replacement-example.ttl) | Conforming | 0 |
| [caselinker-state-machine-extensions-example.ttl](../examples_knowledge_graphs/caselinker-state-machine-extensions-example.ttl) | Conforming | 0 |
| [ceos-federal-law-example.ttl](../examples_knowledge_graphs/ceos-federal-law-example.ttl) | Partial | 23 |
| [conditioning-phase-offense-trajectory-example.ttl](../examples_knowledge_graphs/conditioning-phase-offense-trajectory-example.ttl) | Conforming | 0 |
| [coursing-justice-recantation-101-example.ttl](../examples_knowledge_graphs/coursing-justice-recantation-101-example.ttl) | Partial | 7 |
| [douglas-comprehensive-case.ttl](../examples_knowledge_graphs/douglas-comprehensive-case.ttl) | Partial | 2 |
| [enhanced-investigation-lifecycle.ttl](../examples_knowledge_graphs/enhanced-investigation-lifecycle.ttl) | Partial | 26 |
| [europol-kidflix-operation-example.ttl](../examples_knowledge_graphs/europol-kidflix-operation-example.ttl) | Partial | 7 |
| [ga-hart-county-trafficking-snapchat-example.ttl](../examples_knowledge_graphs/ga-hart-county-trafficking-snapchat-example.ttl) | Partial | 7 |
| [gary-simon-teacher-case-example.ttl](../examples_knowledge_graphs/gary-simon-teacher-case-example.ttl) | Partial | 4 |
| [gufo-phase1-example.ttl](../examples_knowledge_graphs/gufo-phase1-example.ttl) | Conforming | 0 |
| [gufo-phase2-temporal-example.ttl](../examples_knowledge_graphs/gufo-phase2-temporal-example.ttl) | Conforming | 0 |
| [haitian-orphanage-geilenfeld-example.ttl](../examples_knowledge_graphs/haitian-orphanage-geilenfeld-example.ttl) | Partial | 35 |
| [hartford-vermont-case-example.ttl](../examples_knowledge_graphs/hartford-vermont-case-example.ttl) | Partial | 2 |
| [hotline-lifecycle.ttl](../examples_knowledge_graphs/hotline-lifecycle.ttl) | Conforming | 0 |
| [idaho-operation-unhinged-example.ttl](../examples_knowledge_graphs/idaho-operation-unhinged-example.ttl) | Partial | 5 |
| [illinois-attorney-general-case-example.ttl](../examples_knowledge_graphs/illinois-attorney-general-case-example.ttl) | Partial | 4 |
| [international-coordination-example.ttl](../examples_knowledge_graphs/international-coordination-example.ttl) | Partial | 32 |
| [investigation-lifecycle.ttl](../examples_knowledge_graphs/investigation-lifecycle.ttl) | Conforming | 0 |
| [ipie-sr2026-1-tf-csea-systematic-review-example.ttl](../examples_knowledge_graphs/ipie-sr2026-1-tf-csea-systematic-review-example.ttl) | Partial | 28 |
| [ipie-sr2026-1-tf-csea-systematic-review-skeleton.ttl](../examples_knowledge_graphs/ipie-sr2026-1-tf-csea-systematic-review-skeleton.ttl) | Conforming | 0 |
| [account-replacement-event-example.jsonld](../examples_knowledge_graphs/jsonld/account-replacement-event-example.jsonld) | Partial | 4 |
| [affordance-misuse-example.jsonld](../examples_knowledge_graphs/jsonld/affordance-misuse-example.jsonld) | Partial | 4 |
| [channel-migration-event-example.jsonld](../examples_knowledge_graphs/jsonld/channel-migration-event-example.jsonld) | Partial | 4 |
| [coercion-cycle-example.jsonld](../examples_knowledge_graphs/jsonld/coercion-cycle-example.jsonld) | Partial | 3 |
| [k2p-soe-information-example.ttl](../examples_knowledge_graphs/k2p-soe-information-example.ttl) | Partial | 2 |
| [linkedin-gen-community-intelligence-beyond-detection-example.ttl](../examples_knowledge_graphs/linkedin-gen-community-intelligence-beyond-detection-example.ttl) | Partial | 6 |
| [maranville-development-interrupted-childhood-sexual-abuse-example.ttl](../examples_knowledge_graphs/maranville-development-interrupted-childhood-sexual-abuse-example.ttl) | Partial | 2 |
| [maranville-development-interrupted-childhood-sexual-abuse-skeleton.ttl](../examples_knowledge_graphs/maranville-development-interrupted-childhood-sexual-abuse-skeleton.ttl) | Partial | 2 |
| [miami-icac-felipe-lopez-example.ttl](../examples_knowledge_graphs/miami-icac-felipe-lopez-example.ttl) | Partial | 3 |
| [missing-child-response.ttl](../examples_knowledge_graphs/missing-child-response.ttl) | Conforming | 0 |
| [national-icac-directory-example.ttl](../examples_knowledge_graphs/national-icac-directory-example.ttl) | Conforming | 0 |
| [ncmec-cybertipline-data-example.ttl](../examples_knowledge_graphs/ncmec-cybertipline-data-example.ttl) | Conforming | 0 |
| [ndfl-isbell-sentencing-example.jsonld](../examples_knowledge_graphs/ndfl-isbell-sentencing-example.jsonld) | Conforming | 0 |
| [ndfl-isbell-sentencing-example.ttl](../examples_knowledge_graphs/ndfl-isbell-sentencing-example.ttl) | Conforming | 0 |
| [ndfl-isbell-sentencing-skeleton.ttl](../examples_knowledge_graphs/ndfl-isbell-sentencing-skeleton.ttl) | Conforming | 0 |
| [operation-cumberland-ai-csam-example.ttl](../examples_knowledge_graphs/operation-cumberland-ai-csam-example.ttl) | Partial | 18 |
| [operation-restore-justice-example.ttl](../examples_knowledge_graphs/operation-restore-justice-example.ttl) | Conforming | 0 |
| [palmisano-louisiana-registered-offender-example.ttl](../examples_knowledge_graphs/palmisano-louisiana-registered-offender-example.ttl) | Partial | 7 |
| [peer-enterprise-example.ttl](../examples_knowledge_graphs/peer-enterprise-example.ttl) | Conforming | 0 |
| [person-gender-example.ttl](../examples_knowledge_graphs/person-gender-example.ttl) | Conforming | 0 |
| [police1-modern-missing-child-investigations-2026-example.ttl](../examples_knowledge_graphs/police1-modern-missing-child-investigations-2026-example.ttl) | Conforming | 0 |
| [prevention-audiences-example.ttl](../examples_knowledge_graphs/prevention-audiences-example.ttl) | Conforming | 0 |
| [rhode-island-production-case.ttl](../examples_knowledge_graphs/rhode-island-production-case.ttl) | Partial | 19 |
| [sa-jacet-decade-operation-example.ttl](../examples_knowledge_graphs/sa-jacet-decade-operation-example.ttl) | Partial | 28 |
| [safeguarding-example.ttl](../examples_knowledge_graphs/safeguarding-example.ttl) | Conforming | 0 |
| [sex-offender-registry-integration-example.ttl](../examples_knowledge_graphs/sex-offender-registry-integration-example.ttl) | Partial | 24 |
| [synthetic-legal-outcomes-core-example.ttl](../examples_knowledge_graphs/synthetic-legal-outcomes-core-example.ttl) | Partial | 3 |
| [thesun-livestreamed-csea-philippines-2026-example.ttl](../examples_knowledge_graphs/thesun-livestreamed-csea-philippines-2026-example.ttl) | Partial | 10 |
| [us-v-mccormack-ninth-circuit-2017-example.ttl](../examples_knowledge_graphs/us-v-mccormack-ninth-circuit-2017-example.ttl) | Conforming | 0 |
| [utah-dominic-christensen-Autopsy-report.ttl](../examples_knowledge_graphs/utah-dominic-christensen-Autopsy-report.ttl) | Partial | 18 |
| [utah-dominic-christensen-example.ttl](../examples_knowledge_graphs/utah-dominic-christensen-example.ttl) | Partial | 21 |
| [utah-icac-task-force-webpage-example.ttl](../examples_knowledge_graphs/utah-icac-task-force-webpage-example.ttl) | Conforming | 0 |
| [utah-icac-task-force-webpage-skeleton.ttl](../examples_knowledge_graphs/utah-icac-task-force-webpage-skeleton.ttl) | Conforming | 0 |
| [utah-operation-hive-strike-example.ttl](../examples_knowledge_graphs/utah-operation-hive-strike-example.ttl) | Conforming | 0 |
| [valdez-olivar-maryland-case-example.ttl](../examples_knowledge_graphs/valdez-olivar-maryland-case-example.ttl) | Conforming | 0 |
| [vermont-case-example.ttl](../examples_knowledge_graphs/vermont-case-example.ttl) | Partial | 4 |
| [wa-sextortion-case-example.ttl](../examples_knowledge_graphs/wa-sextortion-case-example.ttl) | Partial | 12 |
| [westchester-missing-child-rescue-operation-2026-example.ttl](../examples_knowledge_graphs/westchester-missing-child-rescue-operation-2026-example.ttl) | Partial | 1 |
