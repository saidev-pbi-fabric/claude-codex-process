test_RULE_001_leading_zeros_at_maximum: expected to pass on current code. The quantity check removes leading zeros before comparing the maximum.
test_RULE_002_valid_and_invalid_leap_days: expected to pass on current code. The timestamp check compares the date with its normalized calendar date.
test_RULE_003_known_unmapped_category_has_no_warning: expected to pass on current code. Warnings depend on lookup membership, not the output category text.
test_RULE_004_single_order_with_second_lookup_customer: expected to pass on current code. The customer check searches the lookup for each selected order.
The reconciliation-mismatch branch stays an accepted limit: no input can create the mismatch.
