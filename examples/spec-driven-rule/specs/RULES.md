# Sales order rules

Purpose: define how a small sales order load treats invalid and repeated rows.
Status: Approved for this example by delegation on 2026-12-20. The owner made decision 1 and told Claude to choose decisions 2 to 6. No separate owner sign-off of the final text exists. Re-open any decision by editing it here and updating the tests.
Simplification: this synthetic example uses SQLite as a stand-in for Fabric T-SQL.

Inputs are `orders.csv`, `customers.csv` and `categories.csv`. Order columns are `order_id,customer_id,category,quantity,updated_at`. The output is a SQLite `orders` table with those five columns. The load returns a dictionary with integer `loaded`, `rejected`, `superseded` and `warnings` counts, plus `rejects`, a list of `{order_id, rule, reason}` in input order.

## Decisions the owner must confirm

Each line is a business choice, not a technical one. The current default is what the tests check.

1. **Zero quantity.** Default: rejected (`ZERO_QTY`). The first draft allowed zero. A hardening round changed it to rejected without an owner decision. DECIDED by the owner on 2026-12-20: reject zero. Decisions 2 to 6 were decided by delegation, as shown below.
2. **Quantity maximum.** Default: 2147483647, a technical limit of a 32-bit integer. DECIDED by delegation on 2026-12-20 (the owner told Claude to choose): keep 2147483647 as an example limit. This example has no real business maximum. A real project would set one with the owner.
3. **Repeated order, same timestamp.** Default: the last row in the file wins. DECIDED by delegation on 2026-12-20 (the owner told Claude to choose): keep the last row in the file. Reason: file order is the only signal left when timestamps tie.
4. **Unknown category.** Default: load as `Unmapped` and warn. DECIDED by delegation on 2026-12-20 (the owner told Claude to choose): warn and load as `Unmapped`. Reason: the order still counts while the category list is fixed.
5. **Reconciliation failure.** Default: the load fails with an error when the counts do not add up. DECIDED by delegation on 2026-12-20 (the owner told Claude to choose): stop the whole load with an error. Reason: wrong totals do more harm than a late load.
6. **Reject order when a row has several faults.** Default: missing field, invalid timestamp, malformed quantity, negative quantity, zero quantity, unknown customer. A row gets only the first reason. DECIDED by delegation on 2026-12-20 (the owner told Claude to choose): keep this order.

## Technical conventions (not owner decisions)

- Timestamps use the exact form `YYYY-MM-DDTHH:MM:SSZ` and must be real calendar dates.
- IDs and categories are case-sensitive. Only ASCII space, tab and newline are trimmed from the ends of order fields and lookup values. A non-breaking space stays.
- A blank or missing order field rejects the row. A missing order ID shows as an empty string in the reject entry.
- Quantity is ASCII digits with an optional leading minus sign. Anything else is `INVALID_QTY`.
- Required fields and timestamps are checked before duplicates are selected. Duplicate selection comes before the quantity, customer and category checks. If the selected row then fails, the system does not fall back to an older row.
- Each rejected row has exactly one reason. Superseded rows have their own count and are not rejects. Only loaded rows produce warnings.
- Accepted limit: no input can create a reconciliation mismatch, so that failure branch is not exercised by tests.

## RULE-001

Statement: reject an order with a missing field, a malformed quantity, a quantity above 2147483647, or a quantity of zero or less.
Why it matters: a negative or zero quantity would distort reported sales units.
Severity: stop.
Expected behaviour: exclude the row from `orders`, count it as rejected, and record the first applicable reason.
Worked example: `O2,C1,Books,-2,2025-01-02T10:00:00Z` is rejected as `NEGATIVE_QTY`. `O6,C2,Home,0,2025-01-06T10:00:00Z` is rejected as `ZERO_QTY` (see decision 1).

## RULE-002

Statement: reject an invalid timestamp, and keep only the latest row for each repeated order ID.
Why it matters: a repeated order must not be counted twice, and a row with an unreadable date cannot be placed in time.
Severity: stop.
Expected behaviour: reject rows with an invalid timestamp first. For each remaining order ID, keep the row with the latest timestamp. Count each other row as superseded, even if the kept row is later rejected.
Worked example: `O3,C2,Books,1,2025-01-01T10:00:00Z` is superseded by `O3,C2,Books,4,2025-01-03T10:00:00Z`.

## RULE-003

Statement: map a category outside the category list to `Unmapped` and warn.
Why it matters: the order stays visible in totals while the category list is corrected.
Severity: warn.
Expected behaviour: load the row with category `Unmapped` and add one warning. Rejected and superseded rows add no warning.
Worked example: `O4,C1,Games,2,2025-01-04T10:00:00Z` loads as `Unmapped` with one warning.

## RULE-004

Statement: reject an order whose customer is not in the customer list.
Why it matters: sales must belong to a known customer.
Severity: stop.
Expected behaviour: exclude the row from `orders`, count it as rejected, with reason `UNKNOWN_CUSTOMER`.
Worked example: `O5,C9,Books,1,2025-01-05T10:00:00Z` is rejected.

## RULE-005

Statement: account for every input order row exactly once.
Why it matters: a missing row would make the load totals unreliable.
Severity: stop.
Expected behaviour: input rows = loaded + rejected + superseded. Warnings are separate. A mismatch means the load has failed.
Worked example: the seven fixture rows give three loaded, three rejected and one superseded.
