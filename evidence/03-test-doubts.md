# Step 3 test change, with reason

One test file changed in the implementation step, against the rule "tests frozen".
- File: `examples/spec-driven-rule/tests/test_rules.py`, the helper that reads the result back.
- Change: `with sqlite3.connect(...)` became `with closing(sqlite3.connect(...))` (2 lines added, 1 changed).
- Why: on Windows, `with sqlite3.connect()` ends the transaction but leaves the file open. The temporary folder then could not be deleted, so all 20 tests errored at cleanup. No assertion changed.
- The same defect sat in `transformations/load.py` and was fixed there too (Claude, after Codex hit a sandbox limit on temp folders).
- Lesson: a red run that fails only on a missing module cannot show a test-helper bug. A green run is the first real test of the tests. Run the tests once with a trivial stub before declaring the red run done.

## Later finding (owner-persona read of the rules)

The first spec allowed a quantity of zero. The hardening round (step 2b) changed it to "rejected" as a default decision, with no owner decision. The tests follow the new default. The rules file now lists it as owner decision 1, together with five other business choices, and restores the "why it matters", severity and worked example per rule that the hardening round had dropped. Behaviour is unchanged: 34 tests pass.
Lesson: when a brief tells the builder to "decide with simple defaults", every such default is a business decision and needs an owner flag in the same step.
