# Sales order rules

Purpose: Define how a small sales order load handles invalid and repeated rows.
Status: Draft for owner approval. The statements below are written for an owner to approve; no approval has been recorded.
Simplification: This synthetic example uses SQLite from the Python standard library as a stand-in for Fabric T-SQL.

The input files are `orders.csv`, `customers.csv`, and `categories.csv`. Order fields are `order_id,customer_id,category,quantity,updated_at`. Timestamps use ISO 8601 UTC. Apply duplicate selection first, then validate the selected rows. Each discarded duplicate or rejected selected row counts once as rejected. The output is a SQLite table named `orders` with the same five columns. The result dictionary contains integer counts named `loaded`, `rejected`, and `warnings`. Each loaded row with an unknown category contributes one warning. A rejected row contributes no warning.

## RULE-001

Statement: Reject an order when its quantity is negative.
Why it matters: A negative quantity would reduce reported sales units.
Severity: stop.
Expected behaviour: Exclude the row from `orders` and add one to `rejected`. Zero is allowed.
Worked example: `O2,C1,Books,-2,2025-01-02T10:00:00Z` is rejected.

## RULE-002

Statement: Keep the latest row for each repeated order ID.
Why it matters: A repeated order must not be counted twice.
Severity: stop.
Expected behaviour: Compare `updated_at`; load the row with the latest timestamp if it passes the other rules and count each older row as rejected. For equal timestamps, keep the last row in the file.
Worked example: `O3,C2,Books,1,2025-01-01T10:00:00Z` is rejected in favour of `O3,C2,Books,4,2025-01-03T10:00:00Z`.

## RULE-003

Statement: Map a category outside the category list to `Unmapped` and warn.
Why it matters: The order stays visible while the category list is corrected.
Severity: warn.
Expected behaviour: Load the row with category `Unmapped` and add one to `warnings`.
Worked example: `O4,C1,Games,2,2025-01-04T10:00:00Z` loads with category `Unmapped` and one warning.

## RULE-004

Statement: Reject an order whose customer is absent from the customer list.
Why it matters: Sales must be assigned to a known customer.
Severity: stop.
Expected behaviour: Exclude the row from `orders` and add one to `rejected`.
Worked example: `O5,C9,Books,1,2025-01-05T10:00:00Z` is rejected.

## RULE-005

Statement: Account for every input order row as loaded or rejected.
Why it matters: Missing rows would make the load totals unreliable.
Severity: stop.
Expected behaviour: The input order row count equals `loaded` plus `rejected`; warnings do not add to either count. A mismatch means the load has failed.
Worked example: `O6,C2,Home,0,2025-01-06T10:00:00Z` is one loaded row. Across all seven fixture rows, four load and three are rejected.
