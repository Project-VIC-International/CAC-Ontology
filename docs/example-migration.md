# Migrating example graphs to CAC 3.2.0

[Issue 82](https://github.com/Project-VIC-International/CAC-Ontology/issues/82) identified 1,009 distinct undefined vocabulary IRIs in 43 of 61 Turtle examples. Counting a term once per file gives 1,138 uses. The [decision ledger](example-migration.csv) covers every one of those IRIs. Its scope is the [original report in PR 84](https://github.com/Project-VIC-International/CAC-Ontology/pull/84/files), before the [prefix fix](https://github.com/Project-VIC-International/CAC-Ontology/pull/83). Use the [original graphs at 93de063](https://github.com/Project-VIC-International/CAC-Ontology/tree/93de063951b758dd68a27611638c177fcf910eab/examples_knowledge_graphs) to recover the historical triples.

**Migration changes what queries return.** Thirty original examples preserve unmapped fields in Turtle comments. RDF parsers ignore these comments. The examples are illustrations, including fictional and partial records. A passing vocabulary check provides no assurance that a date, attribution, statistic, or legal claim was verified against its primary source. Check primary sources before reusing case details.

## Reading the ledger

Each row identifies the original expanded IRI, the number of affected files, the disposition, and any replacement IRIs separated by spaces. Multiple decisions in a row indicate context-dependent treatment. This is a historical review record. Validators never use it to allow exceptions.

| Decision | IRIs | Effect |
| --- | ---: | --- |
| unmapped | 555 | The predicate has no supported interpretation in its context. The source field is retained as a non-asserted note. |
| mapped | 143 | Use a supported property or class in the indicated namespace. Inspect domain and range before applying the same change elsewhere. |
| informal | 94 | The text of the old category survives as a [UCO informal type](https://github.com/ucoProject/UCO/blob/1.5.0/ontology/uco/core/core.ttl). An informal type carries no subclass entailments. |
| broadened | 90 | A less specific class or relation is supportable. Specific category descriptions may remain as informal types. |
| declared | 68 | CAC 3.2.0 declares the vocabulary in the affected modules. See the [schema review](reference-review.md). |
| prefix | 45 | The Utah Autopsy example uses namespace IRIs for prefixes. Four terms also needed a property change after expanding the corrected prefixes. |
| undated age | 4 | The graph gives an age without adequate timing for an age-at-time assertion. A note preserves it. |
| dictionary | 3 | EXIF values use [UCO controlled dictionary entries](https://github.com/ucoProject/UCO/blob/1.5.0/ontology/uco/types/types.ttl) with explicit keys. |
| mapped + reshaped | 2 | Locations expressed as strings need location nodes. A location on an action may use the action-specific property. |
| mapped + unmapped | 1 | An explicit term in years maps to sentence duration on a prison sentence. Other uses lacking that context remain notes. |
| reversed | 1 | An earlier role-to-person edge becomes a person-to-role `cacontology:playsRole` edge. |
| annotated + calendar day | 1 | Preserve the precision of a reported date. Remove estimates of exact birthdays inferred from age. |
| annotated | 1 | The four-hour operation is recorded as a note because a finite decimal in days would round the value. |
| redundant | 1 | The unsupported second type added no information beyond the declared child sexual abuse event. |

## Examples to inspect

- In [Bushwick](../examples_knowledge_graphs/bushwick-case-example.ttl), a person plays a trafficking victim role. A social worker receives a school disclosure, and the social worker report carries the staff role. Moving a string onto the street recruitment reporting property would imply a different kind of reporting event.
- In the [phase example](../examples_knowledge_graphs/gufo-phase1-example.ttl), the synthetic participants, roles, events and phases are distinct. The companion [temporal example](../examples_knowledge_graphs/gufo-phase2-temporal-example.ttl) uses the case-sensitive deadline properties declared by the temporal module.
- [UCO identity 1.5.0](https://github.com/ucoProject/UCO/blob/1.5.0/ontology/uco/identity/identity.ttl) expects `identity:birthdate` to be an `xsd:dateTime` on a birth information facet. For seven day-only records the examples use `rdf:value` with `xsd:date` on that facet. This local convention preserves the calendar date without inventing a time of birth. Its value does not match queries limited to `identity:birthdate`. Other entries based on age or apparent first-of-month placeholders omit exact birth dates.
- The [Utah example](../examples_knowledge_graphs/utah-dominic-christensen-example.ttl) keeps the 2021 phone and 2025 email content in distinct facets. The [Miami example](../examples_knowledge_graphs/miami-icac-felipe-lopez-example.ttl) attaches the immigration hold to the booking.
- The [Hartford example](../examples_knowledge_graphs/hartford-vermont-case-example.ttl) previously declared eleven proposed properties inside the example. Those declarations were removed. Only a reviewed ontology module may introduce a term in the project's vocabulary.
- The [enhanced lifecycle fixture](../examples_knowledge_graphs/enhanced-investigation-lifecycle.ttl) uses a reproducible pair of simulated digests. Missing real digests in the Utah Autopsy and Isbell skeleton examples are described as unavailable. Digest length and datatype checks cannot authenticate evidence.

## Regression checks

Run these commands from the repository root with the [test dependencies](../testing/requirements.txt) installed.

```sh
python testing/check_undefined_terms.py --no-baseline
python -m unittest discover -s testing -p test_example_values.py -v
python testing/validate_release.py
```

The first check verifies class and property references against the shipped ontology and locked upstream releases. The value tests check object versus literal use, exact direct XSD ranges, invalid lexical values recognized by RDFLib, and hash format. They also exercise selected migrated relationships. The full gate adds SHACL validation and [checks the combined shape set](../testing/example_profiles.py). A graph may still be incomplete for a domain profile even when all its terms are declared.

When adding an example, identify the source or mark it as synthetic, explain omissions and computed values, and verify that at least one intended query returns the correct binding. If no term fits, propose a sourced declaration and shape or leave the assertion out. Never infer a timestamp, identity or relationship solely to satisfy a constraint.
