# Review actions

- RULE-001 negative and zero coverage: fixed in test_RULE_001_negative_O7_counterexample and test_RULE_001_zero_quantity.
- RULE-002 tie, order and validation: fixed in test_RULE_002_equal_timestamp_O7_counterexample, test_RULE_002_latest_wins_both_file_orders, test_RULE_002_three_duplicates and test_RULE_002_invalid_latest_O8_counterexample.
- RULE-003 multiple warnings and rejected rows: fixed in test_RULE_003_multiple_unknown_categories and test_RULE_003_unknown_rejected_O7_O8_counterexample.
- RULE-004 customer variation: fixed in test_RULE_004_unknown_customer_O7_counterexample and test_RULE_004_multiple_unknown_customers.
- RULE-005 fixed fixture reconciliation: fixed in test_RULE_005_added_valid_O7_counterexample and test_RULE_005_reconciliation_varied_input_size.
- Fixed loader and empty input: fixed in test_RULE_005_empty_orders and test_RULE_005_reconciliation_varied_input_size.
- Missing reject reasons: fixed in test_RULE_001_negative_O7_counterexample and test_RULE_004_multiple_unknown_customers.
- Timestamp format and dates: fixed in test_RULE_002_invalid_timestamp_and_no_date_boundaries.
- Case and whitespace: fixed in test_RULE_003_known_categories_case_and_trim, test_RULE_004_customer_case_sensitive and test_RULE_002_RULE_004_order_ids_case_sensitive.
- Blank and missing fields: fixed in test_RULE_001_missing_fields.
- Quantity formats: fixed in test_RULE_001_malformed_quantity and test_RULE_001_zero_quantity.
- Duplicate accounting: fixed in test_RULE_002_invalid_latest_O8_counterexample. The old review calls the discarded row rejected; the requested decision counts it as superseded.
