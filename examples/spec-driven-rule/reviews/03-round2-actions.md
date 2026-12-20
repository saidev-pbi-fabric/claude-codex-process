# Round 2 review actions

- Precedence: tests added: test_RULE_001_RULE_002_RULE_004_combined_defect_precedence, test_RULE_001_RULE_002_RULE_004_rejects_remain_in_input_order. Malformed, negative, and zero quantities cannot occur together in one quantity field.
- Quantity upper bound: tests added: test_RULE_001_maximum_quantity_loads, test_RULE_001_above_maximum_quantity_rejected, test_RULE_001_RULE_002_RULE_004_combined_defect_precedence.
- Invalid timestamp duplicate: tests added: test_RULE_002_invalid_later_duplicate_rejected_older_valid_loads.
- Superseded unknown category: tests added: test_RULE_003_superseded_unknown_category_has_no_warning.
- Padded lookups: tests added: test_RULE_003_padded_category_lookup_matches, test_RULE_004_padded_customer_lookup_matches.
- Whitespace: tests added: test_RULE_004_nonbreaking_space_in_customer_is_not_trimmed, test_RULE_004_other_ascii_whitespace_is_not_trimmed.
- Reconciliation mismatch: accepted limit: reconciliation failure branch is not exercised by input-level tests; input alone cannot force a mismatch.
