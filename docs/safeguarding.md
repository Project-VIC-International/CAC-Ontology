# Safeguarding records in CAC Ontology 3.2.0

The examples use fictional people and records. Record the source behind each assertion and protect sensitive data under the [security design](design.md). The prevention resource examples use public sources.

## People, roles and exploitation events

Use a separate role node for each capacity in which a person participated. In the [safeguarding example](../examples_knowledge_graphs/safeguarding-example.ttl), one child bears both a `cacontology:VictimRole` and a `cacontology:CoercedParticipantRole`. Each role refers to the same investigation and incident. The latter role requires an event link through `cacontology:participatesInEvent`. Typing that role node as an offender violates its shape. The model leaves any assessment of culpability to the appropriate decision maker.

Use `cacontology:ChildCriminalExploitationEvent` for exploitation of a child to carry out criminal activity. This is a specialization of `cac-core:ExploitationEvent`. Give the event a human-readable label. Sexual and criminal exploitation can co-occur. Record the forms supported by the evidence. This distinction follows the [Home Office disruption toolkit](https://www.gov.uk/government/publications/child-exploitation-disruption-toolkit/child-exploitation-disruption-toolkit-accessible), especially the sections on identifying exploitation and disrupting harm.

### Gender as stated in a source

In the [person example](../examples_knowledge_graphs/person-gender-example.ttl), `cacontology:gender` belongs to the person who bears the role. It remains separate from registry sex, a persona's claimed gender and a targeting preference. The 3.2.0 property is a temporary CAC extension pending [upstream consideration](https://github.com/Project-VIC-International/CAC-Ontology/issues/76).

| Source record | Action |
| --- | --- |
| Explicitly states male or female | Record `Male` or `Female` only when needed. |
| Explicitly says gender is unknown | Record `Unknown` if relevant. |
| Silent | Omit the property. |
| Gives a value outside the profile or conflicting values | Preserve the source in the controlled evidence record. Leave the property unset pending review. |

Never infer gender from a name, role, appearance or automated analysis. The shape checks person typing, datatype, allowed values and cardinality. Reviewers still need to verify the statement against the source.

## Orders and notices

`cacontology-legal-outcomes:NonChargingInstrument` represents a distinct legal document. Use `ProtectiveOrder` for a person's safety or care and `PreventiveOrder` for restrictions intended to avert harm. An instrument may serve both purposes. Record its label and whichever details the document supports.

- Link the applicant, issuer, subject and protected person separately. A subject may be an identity or a place.
- Represent each term and each reported breach as a separate `uco-core:Assertion` with a `uco-core:statement`. Keep allegations, orders and judgments distinct.
- Use `isInterim` only when the source establishes the status. `effectiveFrom` must precede `effectiveUntil` when both times are available. Use `instrumentDuration` for a stated duration such as `P14D`. Avoid inventing a precise date or time from a duration.

The [safeguarding query](../example_SPARQL_queries/safeguarding.rq) returns the child, incident, order, term and reported breach. The [JSON-LD context](../contexts/cacontology-legal-outcomes.jsonld) preserves object references and literal datatypes.

## Enterprises with no reported hierarchy

In the [peer enterprise example](../examples_knowledge_graphs/peer-enterprise-example.ttl), the [query](../example_SPARQL_queries/peer-enterprise.rq) returns four members, the cited statute and the operating window. The absence of a hierarchy or leadership relation only describes the graph. Use `leadershipCount` zero when supported explicitly.

The shape still requires two or more members and at least one exploitation relation. A supplied hierarchy must be unique and typed as `EnterpriseHierarchy`. At three or more reported leaders the conditional rule also requires `LeadershipStructure`. Include both types when validating without inference. Supplied leadership relations must be gUFO relators. The 3.2.0 ontology removes the reversed subproperty assertion that previously implied each member was a gUFO collection.

These are graph constraints. Conformance alone cannot establish the legal elements of [18 U.S.C. § 2252A(g)](https://uscode.house.gov/us/usc/119-120/t18/s2252A/).

## Resources for multiple audiences

Repeat `cacontology-prevention:targetAudience` for each audience in the source. Existing strings remain valid. `youth` and `victim_survivor` describe intended readers. A general educational resource may omit its audience. Prevention materials and safety guidelines still require at least one.

The [resource example](../examples_knowledge_graphs/prevention-audiences-example.ttl) cites the Internet Watch Foundation's campaign report and NeedHelpNow.ca. The [audience query](../example_SPARQL_queries/prevention-audiences.rq) returns parents and educators for the adult resources, plus youth and victim/survivor tags for NeedHelpNow.ca.

## Reproduce the checks

From the repository root with the testing dependencies installed, run both suites.

```sh
python -m unittest discover -s testing -p test_person_gender.py -v
python -m unittest discover -s testing -p test_safeguarding.py -v
```

The tests execute the example queries, check reported violations after specific mutations, and expand a JSON-LD order. They check the competency questions and decisions in [#51](https://github.com/Project-VIC-International/CAC-Ontology/issues/51), [#59](https://github.com/Project-VIC-International/CAC-Ontology/issues/59), [#64](https://github.com/Project-VIC-International/CAC-Ontology/issues/64), [#65](https://github.com/Project-VIC-International/CAC-Ontology/issues/65), [#66](https://github.com/Project-VIC-International/CAC-Ontology/issues/66) and [#76](https://github.com/Project-VIC-International/CAC-Ontology/issues/76).
