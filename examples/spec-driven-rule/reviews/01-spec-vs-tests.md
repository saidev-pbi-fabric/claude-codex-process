# Spec versus test review

## Verdicts

- RULE-001: weak. One negative quantity and zero are checked, but other inputs and interactions are not varied.
- RULE-002: weak. The later timestamp wins in one file order; equal timestamps, reversed order, and validation after selection are untested.
- RULE-003: weak. One unknown category maps and warns, but warning counts for multiple unknowns and rejected rows are untested.
- RULE-004: weak. One unknown customer is absent from output, but the tests do not vary customers or isolate the reject count.
- RULE-005: weak. Counts and table size reconcile for one fixture, but the tests do not establish reconciliation or failure on other inputs.

## Counter-examples

Each example is a hypothetical change or addition to the fixture, not a claim that the existing tests run it. The order row format is `order_id,customer_id,category,quantity,updated_at`. A loader hard-coded to the current fixture can pass every current test while mishandling all of these examples.

- RULE-001: Add `O7,C1,Books,-1,2025-01-07T10:00:00Z`. A loader that rejects only order O2 could load this negative quantity.
- RULE-002: Add these two rows in this order. The second must win on the timestamp tie, but a first-row tie breaker passes the current tests:
  `O7,C1,Books,1,2025-01-07T10:00:00Z`
  `O7,C1,Books,2,2025-01-07T10:00:00Z`
  Also, add the following pair: the later invalid row is selected and rejected, and the older row is discarded and rejected. Falling back to the older valid row would be wrong:
  `O8,C1,Books,1,2025-01-07T10:00:00Z`
  `O8,C1,Books,-1,2025-01-08T10:00:00Z`
- RULE-003: Add `O7,C1,Toys,1,2025-01-07T10:00:00Z` and `O8,C9,Toys,1,2025-01-07T10:00:00Z`. The first loads as `Unmapped` with a warning; the second is rejected and adds no warning. A fixed warning count of one passes today.
- RULE-004: Add `O7,C8,Books,1,2025-01-07T10:00:00Z`. A loader that rejects only customer C9 could load this row.
- RULE-005: Add `O7,C1,Books,1,2025-01-07T10:00:00Z`. A loader that ignores it and returns the existing four rows and counts of four loaded and three rejected passes the current fixed-fixture tests, but fails to account for eight input rows.

The existing tests check the full content of O1, O3, O4 and O6, and the absence of O2 and O5. Rejected and warning totals are aggregate counts; they do not identify which input caused each count. No fixture exercises equal timestamps, a selected invalid duplicate, a rejected row with an unknown category, or multiple warning rows. A loader can return those four expected rows and constant counts without reading any input and pass the suite. Reject reasons are not asserted, and the spec does not require a reason field or reject log.

## Owner decisions

1. Do timestamps always have the exact `YYYY-MM-DDTHH:MM:SSZ` form, or may ISO 8601 UTC include offsets or fractional seconds? Define invalid or missing timestamp handling.
2. Are order IDs, customer IDs and categories case-sensitive, and is surrounding whitespace significant?
3. How should blank, missing or null fields be interpreted, including blank quantity, customer, category and order ID?
4. What quantity formats and ranges are valid, and what happens to malformed or non-integer values?
5. Are there allowed date boundaries, and what should happen to dates outside them? The spec currently states none.

## Fix list

1. Run the loader against independently constructed fixture directories and assert the complete output rows and counts for each case, including an empty file and an added valid row.
2. Test duplicate order in both file orders, equal timestamps, three duplicates, and an invalid latest row. Assert each discarded or rejected row is counted once.
3. Test multiple unknown categories, known categories, and unknown categories on rejected rows; assert mapped values and warning totals.
4. Isolate negative quantities, zero, and multiple unknown customers in separate cases so each rejection and count is attributable.
5. Specify input normalization, invalid values and date boundaries; add tests for the chosen behavior. Decide whether reject reasons are required, and assert them if so.
