# Sales order rules

Status: Draft for owner approval. No approval has been recorded. SQLite stands in for Fabric T-SQL in this synthetic example.

Inputs are `orders.csv`, `customers.csv`, and `categories.csv`. Order columns are `order_id,customer_id,category,quantity,updated_at`. The output is a SQLite `orders` table with those five columns. Quantity is stored as an integer. Input order means CSV record order, excluding the header.

## Decisions for this example (not an owner sign-off)

- Timestamps must be real calendar timestamps in exact `YYYY-MM-DDTHH:MM:SSZ` form. There are no date boundaries beyond this validity check.
- Order IDs, customer IDs, and categories are case-sensitive. Trim only ASCII space, tab, and newline characters from the ends of all order fields and lookup values before use. Other characters, including non-breaking spaces, remain.
- A blank or missing order field rejects the row. A missing order ID is recorded as an empty string in the reject entry.
- Quantity must contain ASCII digits with an optional leading minus sign and represent a whole number. Zero and negative quantities are rejected. The maximum is 2147483647; a larger quantity is rejected with `INVALID_QTY`.
- Check required fields and timestamp validity before duplicate selection. Reject such rows individually. Among the remaining rows, select duplicates before checking quantity, customer, or category; do not fall back if the selected row fails validation.
- Each rejected row has exactly one reason. Apply precedence: missing field (`RULE-001`, `MISSING_FIELD`), invalid timestamp (`RULE-002`, `INVALID_TIMESTAMP`), malformed quantity (`RULE-001`, `INVALID_QTY`), negative quantity (`RULE-001`, `NEGATIVE_QTY`), zero quantity (`RULE-001`, `ZERO_QTY`), unknown customer (`RULE-004`, `UNKNOWN_CUSTOMER`).
- A quantity above the maximum has `INVALID_QTY` precedence. Invalid timestamps are rejected before duplicate selection, so an older valid duplicate can load. Warnings count loaded rows only.
- Accepted limit: reconciliation failure branch is not exercised by input-level tests.

Return a dictionary with integer `loaded`, `rejected`, `superseded`, and `warnings` counts, plus `rejects`, a list of `{order_id, rule, reason}` dictionaries in input order. Superseded rows have their own count and are not rejects. Only loaded rows can produce warnings.

## RULE-001

Reject missing fields, malformed quantities, quantities above 2147483647, and quantities of zero or less. A valid quantity is a whole number from 1 through 2147483647. Record the applicable reason and exclude the row from `orders`.

## RULE-002

Reject an invalid timestamp. For each remaining order ID, select the row with the latest timestamp; on a tie select the last row in the file. Count each other row as `superseded`, even if the selected row is later rejected.

## RULE-003

For each loaded row, retain a category found in the category list. Map any other category to `Unmapped` and add one warning. Rejected and superseded rows produce no warnings.

## RULE-004

Reject a selected order whose customer is absent from the customer list, with reason `UNKNOWN_CUSTOMER`.

## RULE-005

Every input order row is counted exactly once: `input rows = loaded + rejected + superseded`. The loaded count equals the number of rows in `orders`; the rejected count equals the number of reject entries. Warnings are separate from these counts. A mismatch means the load has failed.
