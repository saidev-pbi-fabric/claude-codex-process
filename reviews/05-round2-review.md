# Round 2 independent review

Verdict: **request changes**. The saved runs support the round-two test counts, and the specified SQL fixes are present. The privacy history and several public claims still need correction. Tests were not run for this review.

## Previous fix list

1. **PARTIAL, not done:** Current saved tracebacks and `docs/diagrams/spec-to-evidence.delivery.json` use `<user>`. Commit `68469d1` made the substitutions, but earlier reachable commits retain the paths. Every commit message also has a co-author email outside the allowed repository-author exception. The working-tree receipt still contains a UUID; its status needs a sharing decision.
2. **PASS, done:** `examples/spec-driven-rule/specs/RULES.md` defines a maximum of 2147483647 and trims only space, tab and newline. `transformations/04_validate.sql` checks the positive magnitude as text before conversion, including leading zeros; `02_required_timestamp.sql`, `04_validate.sql` and `05_load_reconcile.sql` use the specified trim set. Boundary and whitespace tests are in `tests/test_rules.py`. The extra 64-bit range check in `05_load_reconcile.sql` is redundant under the 32-bit limit; simplifying it is optional.
3. **PASS, done:** `tests/test_rules.py` adds combined defects, invalid timestamp duplicates, superseded unknown categories and padded customer and category lookups. `6f5daf1` contains these additions.
4. **PARTIAL, accepted limit:** `reviews/03-round2-actions.md` and `specs/RULES.md` explicitly accept that input-level tests do not exercise a reconciliation mismatch. A controlled boundary injection could still test the required failure branch; ordinary input alone does not create the mismatch.
5. **PARTIAL, not done:** `docs/how-we-work.html` limits the overwrite claim to a new label. Both process pages give the helper change as two additions and one deletion, but call `03-frozen-tests.txt` a diff when it is a diff summary. `README.md` still says the folder is created with a label, although `run_tests.py` creates it unconditionally. The earlier changes to `02-red-hardened.txt` are not explained in the pages, and `02-trace.txt` is no longer the current 30-test trace.
6. **PARTIAL, accepted limit:** `specs/RULES.md` records that approval is pending, but no owner approval exists. The plan's `evidence/02-green.txt` remains absent; the actual saved run is `evidence/03-green.txt`, without a clear explanation of the filename deviation.
7. **PARTIAL, not done:** HTML calls some role and independence details reported process and discloses path edits, but Markdown and README do not consistently qualify those claims. The follow-up exists as `reviews/04-whole-repo-review.md` and `reviews/03-round2-actions.md`, yet the pages still describe it as planned. No complete prior privacy or style scan is evidenced.

## Round-two evidence

**PASS on saved evidence, not an independent rerun.** `evidence/round2-red-tests.txt` reports 30 tests and five assertion failures: two quantity cases and three whitespace subcases. They are assertion failures, not import errors; five failures comprise three test methods. `evidence/round2-green-tests.txt` reports 30 tests, OK, and exit 0. `git show --stat 6f5daf1` places tests and red output before SQL changes in `68469d1`; no test file changes in that later commit. The red output was later edited to replace user paths; `git diff 6f5daf1 68469d1 -- evidence/round2-red-tests.txt` shows those substitutions. Saved output and commit order support the account, but cannot authenticate the execution independently.

## Counterexamples to test completeness

**PARTIAL.** Each example describes a hypothetical faulty implementation that could pass the current cases, not a demonstrated defect in the current SQL. Rows use `(order_id, customer_id, category, quantity, updated_at)` and timestamp `2025-01-07T10:00:00Z`, unless specified.

- RULE-001: `('O7','C1','Books','0002147483647', timestamp)` should load 2147483647. An implementation that rejects all quantities longer than 10 characters can pass the tested boundaries.
- RULE-002: `('O7','C1','Books','1','2024-02-29T10:00:00Z')` is valid. An implementation that rejects every February 29 can pass the tested invalid date and 2099 cases.
- RULE-003: `('O7','C1','Unmapped','1',timestamp)` with `Unmapped` in the category lookup should load without warning. An implementation that warns whenever the resulting category equals `Unmapped` can pass the current known and unknown examples.
- RULE-004: `('O7','C2','Books','1',timestamp)` with lookup `('C2','Bo')` should load. An implementation that rejects this customer only when it is the sole order can pass the cases, which exercise C2 in multirow inputs.
- RULE-005: For `('O7','C1','Books','1',timestamp)`, inject a reconciliation count mismatch after loading: the load must fail. A loader that omits the mismatch check can pass all 30 because none injects one. This is a boundary fault scenario, not an input-only counterexample.

## Claims audit

**PARTIAL.** `README.md`, `docs/how-we-work.md` and `docs/how-we-work.html` correctly support five rules, the 5 to 20 to 30 test progression, and five first-review weak verdicts via `specs/RULES.md`, saved red/green runs and `reviews/01-spec-vs-tests.md`. HTML's ten added tests and five failed assertions match `6f5daf1` and the saved output. These demonstrate recorded results, not independent proof of execution or future results. The draft/no-recorded-approval statement is supported. SQLite is the intentional stand-in; Fabric deployment and schedules are not demonstrated.

The Markdown flow and roles sections state as fact who briefed, ran and reviewed, and claim a fresh review has no builder context. HTML qualifies some of this under "Described only", but its flow and role panels state it without qualification; README calls the review independent. Neither git nor the saved output proves identity, independence, session context or the claim of one engineer in all three files. Label these consistently as reported process. README and Markdown say the whole-repository review is planned or outstanding despite `reviews/04-whole-repo-review.md`, the round-two actions, and commits `e272aa6`, `6f5daf1` and `68469d1`; HTML also retains planned language. The claimed absence of real silver IDs is a scope statement, not proof of external systems.

Both pages call `02-trace.txt` current, although `round2-green-trace.txt` includes the ten added tests. Both call `03-frozen-tests.txt` a diff; it is a summary, with the actual change in `git show 0e75d4a`. The HTML discloses path substitution in saved output; Markdown and README do not. Git also shows edits to the hardened red evidence before privacy cleanup, which are not explained by that disclosure. A new label avoids overwriting differently named evidence, but reusing a label overwrites it. README's unlabeled runner description omits unconditional directory creation.

## Privacy and review scope

**FAIL for sharing full history; PARTIAL for the working folder.** A recursive hidden-file text and binary-as-text search outside `.git` found no literal local user name, employer name or email in current files. It found the diagram receipt UUID in `docs/diagrams/spec-to-evidence.delivery.json`, a provenance receipt rather than an identified workspace or item ID; verify whether it may be shared. Placeholder paths are not user names. `git log --all --format=full` shows the allowed repository noreply author and an additional co-author email in every commit. Earlier commits contain the original user paths in evidence and the diagram receipt, including `6f5daf1`; sanitizing the current files does not sanitize history. The full-history search was scoped to these known leaks and commit metadata, not a scan of every historical blob. Binary images were searched as bytes, not visually or with OCR, and arbitrary unknown employer names or opaque IDs cannot be ruled out by pattern search.

Review axes: staged SQL and parameterized inserts are understandable; no injection issue was established in the reviewed data path. No large-scale performance or Fabric behavior is established by the small SQLite fixtures. The redundant range check is a simplification opportunity, not a blocker. Method: `agent-skills:code-review-and-quality`; prose reviewed with the requested humanizer skill. Test-driven development was skipped as requested.

## Fix list

1. Decide how to share history containing user paths and the additional co-author email; assess the receipt ID and inspect images before claiming a clean privacy scan.
2. Correct stale review status, qualify reported roles and independence consistently, and remove or qualify the one-engineer claim.
3. Correct the runner side effect, old trace link and frozen-diff description; disclose privacy substitutions and explain earlier red-evidence edits and the green filename deviation.
4. Add focused tests for leading-zero quantities, a valid leap day, a known `Unmapped` category, and a single-row C2 lookup; add a controlled reconciliation mismatch test or retain its explicit acceptance.
5. Obtain owner approval or keep the rules explicitly draft; verify remaining process and style claims before publishing.
