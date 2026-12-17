# Missing-child response in CAC 3.2.0

Use `mc:` for `https://cacontology.projectvic.org/missing-child#`. The [ontology](../ontology/cacontology-missing-child.ttl) and [SHACL shapes](../ontology/cacontology-missing-child-shapes.ttl) cover reports, alerts, leads, searches and canvasses. Each term cites its source. The [fictional case](../examples_knowledge_graphs/missing-child-response.ttl) includes every new class. It starts with a sighting, follows an alternative advisory and a roadblock lead, and ends with reclassification and cancellation.

## Record the timeline

Give each sighting its own `LastSeenEvent`, witness and point last seen. Store the sighting time in `uco-core:startTime`. A separate `MissingChildReport` records discovery in `discoveredMissingTime` and receipt in `uco-action:startTime`. Link both records to the child. A later action may establish a different `lastKnownPoint`. For each classification change, add a dated `CaseClassificationAction` linked to the same CASE investigation.

Use `xsd:dateTime` on UCO times, including a zone offset for comparisons. Use `xsd:dateTimeStamp` with an explicit offset or Z for CAC discovery, intake, assignment, due and retention times. The [timeline query](../example_SPARQL_queries/missing-child-timeline.rq) returns the clock values separately. In the example, discovery follows the sighting by 35 minutes and report receipt follows discovery by 38 minutes.

For US records, link an `NCICEntryAction` to the report with `entryForReport`. Only Missing Person File entries require a missing-person category. A warning flags an entry more than two hours after receipt. A missing link or timestamp can prevent this comparison. Review unbound results in the timeline query as well. This check covers one timing question under [34 USC § 41308(3)](https://www.law.cornell.edu/uscode/text/34/41308) and cannot establish compliance.

Sources include [NCMEC’s guide, Appendix C](https://www.missingkids.org/content/dam/missingkids/pdfs/publications/nc74.pdf#page=213), [NISMART-2, Table 3](https://www.ojp.gov/pdffiles1/ojjdp/196465.pdf#page=6), and the [FBI Missing Person File categories](https://www.fbi.gov/file-repository/2025-ncic-missing-person-and-unidentified-person-statistics.pdf#page=2). CAC adapts the episode labels and adds an unresolved `unknown` option.

## Preserve the decision and alert history

Record the coordinator as performer of `AlertCriteriaEvaluation`. Each `CriterionAssessment` carries one criterion and one status. Keep `unknown` distinct from `not_met`. Additional local criteria produce a warning. A declined decision requires an `alternativeAction`. The [declined alerts query](../example_SPARQL_queries/missing-child-alerts.rq) returns the unresolved or unmet criteria and any recorded alternative. It never determines eligibility.

Use a new `PublicAlertAction` for each issuance, update or cancellation. Updates and cancellations identify their predecessor with `updatesAlert`. Store each separate partner contact as an `ExternalNotificationAction` with its timestamp and destination. See the [DOJ guidelines](https://amberalert.ojp.gov/about/guidelines-for-issuing-alerts) and [OJJDP best practices, PDF pages 24–25 and 34–36](https://ojjdp.ojp.gov/sites/ojjdp/files/pubs/252759.pdf#page=24).

## Assign and close leads

Group leads with `uco-core:object` on `investigation:Investigation`. Lead numbers are strings unique within that investigation. The [workload query](../example_SPARQL_queries/missing-child-leads.rq) lists open immediate and priority leads, including those without an assignee. Model one primary investigator with `uco-action:performer`. Supply an explicit local deadline. Keep the current priority on the lead and add a dated `LeadReprioritization` for each change.

The [MACE lead sheet](https://iljoa.com/sites/default/files/inline-files/MACE%20Lead%20Sheet%201.2.pdf) informs the intake, assignment and priority fields. CAC extends the completion and follow-up options with `unfounded`, `duplicate` and `referred`. The UCO action status `Complete/Finish` requires a disposition and closer. An unfounded disposition also requires a rationale.

## Distinguish negative results from missing records

The [segment query](../example_SPARQL_queries/missing-child-search.rq) retains segments with no recorded search. A search requires one outcome. A `nothing_found` result excludes clues, whereas `clue_found` requires at least one. Record probability of area on the segment and probability of detection on each search as decimals from zero to one. They represent different estimates. Use one segment per action when comparing segment-specific estimates. For repeat searches, review assumptions about independence before combining probabilities. See the [Land SAR Addendum, glossary and § 5-9](https://usngi.org/wp-content/uploads/2023/06/Published_Land-SAR-Addendum-1118111.pdf#page=21).

Give each contact a type and outcome. For `no_answer`, record a planned revisit or link a later, dated contact with `recanvassOf`. Link questionnaire versions via `prov:wasRevisionOf`. Use `physical:Vehicle` for ordinary vehicle descriptions. Only use `physical:SuspectVehicle` when the evidence supports that additional classification.

The [video query](../example_SPARQL_queries/missing-child-video.rq) finds unretrieved sources with deadlines in the next 24 hours and retrieved footage awaiting review. The 24-hour window is a CAC review aid. Actual retention depends on the source. See the [CART implementation guide, PDF page 15](https://amberadvocate.org/wp-content/uploads/2024/10/CART_IMPLEMENTATION_GUIDE_2024.pdf#page=15).

## Verify a change

Run `python -m unittest testing.test_missing_child` from the repository root. The [tests](../testing/test_missing_child.py) execute all five queries and mutate the fixture to check missing fields, duplicate numbers, conflicting outcomes, cyclic updates, time boundaries and warning severity. Include the spine and synthesis shapes when validating an integrated case. Those profiles also check labels, performers and action objects.

The vocabulary and application-specific choices are tracked in [#69](https://github.com/Project-VIC-International/CAC-Ontology/issues/69), [#70](https://github.com/Project-VIC-International/CAC-Ontology/issues/70), [#71](https://github.com/Project-VIC-International/CAC-Ontology/issues/71) and [#72](https://github.com/Project-VIC-International/CAC-Ontology/issues/72).
