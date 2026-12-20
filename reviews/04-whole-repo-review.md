# Whole-repository review

Verdict: request changes. The example has useful behavior tests, but privacy leaks, untested specification edges, and an unsupported evidence-preservation claim need attention. This review precedes the planned owner follow-up.

## Plan: each done line

- Step 1, rule trace: PASS. `specs/RULES.md`, `tests/test_rules.py` and `trace.py` under `examples/spec-driven-rule/` map all five IDs; `evidence/02-trace.txt` shows the current mapping. The trace also rejects unknown IDs and unnamed tests.
- Step 1, red for missing implementation: PASS. `evidence/01-red.txt` reports five errors from the missing `transformations` module and exit code 1.
- Step 1, before/after test count: PASS. `docs/how-we-work.md` reports 5 original tests; the baseline commit `3acf98f` has no tests and `evidence/01-red.txt` reports 5.
- Step 2, saved review and verdicts: PASS. `examples/spec-driven-rule/reviews/01-spec-vs-tests.md` gives five weak verdicts and counterexamples. Its location is within the example, not root `reviews/`; the plan uses a relative path without specifying the base.
- Step 2, weak findings addressed or accepted: PASS for the specific counterexamples. `examples/spec-driven-rule/reviews/02-review-actions.md` maps each to tests; later gaps remain, as noted below.
- Step 3, passing run and counts: PARTIAL. `evidence/03-green.txt` reports 20 passing tests after 20 hardened tests in `evidence/02-red-hardened.txt`; the plan names `evidence/02-green.txt`, which does not exist. My run hit sandbox temp-folder permission errors, so I could not independently confirm the green run.
- Step 3, test changes explained: PASS. Commit `0e75d4a` and `evidence/03-test-doubts.md` explain the `closing` helper change; no assertion changed.
- Step 4, Edge and screenshot: PASS on saved evidence. `evidence/04-page-check.txt` reports 1366 for both widths and `docs/proofs/how-we-work-1366.png` exists. I did not rerun Edge.
- Step 4, humanizer and em dash search: PARTIAL. No saved record establishes humanizer ran on all prose or documents a complete search. The review prose uses the requested humanizer method; this does not establish the earlier step.
- Step 4, evidence versus description: PASS. `docs/how-we-work.html` separates proven evidence from described-only items, subject to the claim corrections below.
- Step 5, findings read and acted on: PARTIAL. This review is being written; Claude's response and any fixes are not yet evidenced.
- Step 5, privacy search: FAIL. Saved tracebacks and the diagram receipt contain local user paths; see privacy below. The receipt ID is allowed by this brief, but the path is not.
- Step 5, local commits and no remote/push: PARTIAL. `git log` shows six local commits on `feature/v0-example`; `git remote -v` returned no configured remote. Absence of a remote does not prove no historical push.

## Honesty: PARTIAL

- `README.md`, `docs/how-we-work.md` and `docs/how-we-work.html` correctly say approval is not recorded; `specs/RULES.md` calls the rules draft. The plan's owner-approved wording remains unmet. The five weak verdicts and growth from 5 to 20 are supported by `reviews/01-spec-vs-tests.md`, `evidence/01-red.txt` and `evidence/03-green.txt`.
- `evidence/02-red-hardened.txt` really ends with 20 missing-module errors and exit 1; `evidence/03-green.txt` reports 20 passing and exit 0. Git history shows the red file changed in steps 3 and 4, so the current file and its history should be preserved and explained rather than treated as immutable original output.
- `docs/how-we-work.md`, `docs/how-we-work.html`, `evidence/03-test-doubts.md` and commit `0e75d4a` disclose the test helper change. The phrase "one 2-line change" in the pages is imprecise: `evidence/03-frozen-tests.txt` shows two insertions and one deletion. The evidence is a diff summary, not the diff itself; the actual diff is in git.
- `docs/how-we-work.html` says separate files mean a rerun cannot overwrite proof. `examples/spec-driven-rule/run_tests.py` writes to label-derived paths and can overwrite them if the same label is reused. Separate names protect only runs using different labels.
- The specific claims about who ran, briefed, reviewed, and had no builder context, plus the single-engineer claim in `README.md` and both process pages, are not independently established by saved logs or git. They may be true, but identify them as reported process rather than proven facts. The green output is evidence of a run, not proof of every future run.

## Spec and tests: FAIL

All five rule IDs have tests; none is wholly untested. The following counterexamples can pass the existing suite while violating the specification. Paths below are under `examples/spec-driven-rule/`.

- RULE-001: `tests/test_rules.py` does not exercise precedence with two simultaneous defects. A loader that reports `UNKNOWN_CUSTOMER` for a row with quantity `0` and customer `C9` passes the existing single-defect cases but violates `specs/RULES.md`, which requires `ZERO_QTY` first. Separately, `transformations/05_load_reconcile.sql` fails the whole load for a valid positive quantity `9223372036854775808`; the spec gives no upper bound and says positive whole numbers are valid. Specify a range and failure behavior or support the promised range.
- RULE-002: No test combines an invalid timestamp with a valid duplicate of the same ID. An implementation that selects the invalid later row before timestamp validation can pass the existing independent timestamp and duplicate tests, but should reject the invalid row and load the valid one. Add this case.
- RULE-003: The suite checks an unknown category on a rejected row but not on a superseded row. An implementation that warns for a superseded `Toys` row and counts it as a warning passes existing examples but violates the loaded-only warning rule. Add a duplicate with an unknown category on the superseded row.
- RULE-004: Lookup trimming is specified but `tests/test_rules.py` only trims order fields; its lookup values are already clean. A loader that fails to trim a customer lookup value such as ` C1 ` rejects a valid order while passing the suite. Test padded lookup values; similarly test padded category lookup values for RULE-003.
- RULE-005: There is no injected mismatch test. A loader that returns normal results for all tested inputs but silently accepts a reconciliation mismatch violates the required failure behavior. Add a controlled mismatch test at the reconciliation boundary.
- `transformations/02_required_timestamp.sql` trims only ASCII whitespace, although the specification says surrounding whitespace without that restriction. For example, a nonbreaking space around an otherwise valid customer ID is not trimmed. Define whitespace precisely or implement the broader promise. Reject-order and mixed early/late reject precedence also lack targeted tests.

## Privacy: FAIL

`evidence/01-red.txt`, `evidence/01-combined.txt` and `evidence/02-red-hardened.txt` contain traceback paths with a local user name. `docs/diagrams/spec-to-evidence.delivery.json` contains absolute input and output paths with that name. Remove or sanitize paths while preserving the substantive evidence and disclose the edit. The receipt ID in that vendor file is an allowed provenance ID under this brief. `fixtures/customers.csv` contains example first names, described as synthetic; their real-world identity cannot be independently established. Git commit authors and co-author emails are present in history; the plan exempts the repo noreply author, but the additional co-author noreply address should be assessed against the stated email rule before sharing.

## Style and reproducibility: PARTIAL

The process prose is mostly direct; the HTML headline uses three short imperatives but conveys the flow. I found no material filler requiring a separate fix. A complete em dash and privacy scan of the large generated diagram HTML and binary images was not independently established, so do not treat this as a clean full-repo scan.

The runner uses `sys.executable`, relative `Path` resolution and the Python standard library, with no hard-coded user path in the test runner or loader. `tests/test_rules.py` requires writable temporary directories; this sandbox denied access. Windows green output exists in `evidence/03-green.txt`; macOS and Linux were not run. `docs/proofs/*.cjs` depend on a Windows-specific APPDATA Playwright installation, but those scripts are not needed to run the example. `run_tests.py` creates `evidence/` even without a label, so the statement that the runner only prints is not literally true if that directory is absent.

Review method: `agent-skills:code-review-and-quality` and the requested humanizer skill. Correctness and test gaps are above; the SQL is parameterized, the staged flow is readable, and no performance conclusion for large datasets follows from these small fixtures. Generated diagram HTML is very large and was not manually reviewed line by line; images were not visually inspected. No claim is made that every byte or hidden historical object received a semantic review.

## Fix list

1. Sanitize user-specific paths in saved evidence and diagram receipt; review history and email exposure before sharing.
2. Decide and document quantity range and whitespace semantics; make SQL and spec agree and add boundary tests.
3. Add combined-defect, invalid-duplicate, superseded-warning and padded-lookup tests.
4. Exercise reconciliation failure with a controlled mismatch.
5. Correct the rerun overwrite claim, runner side-effect wording, and frozen-test diff description; explain the red evidence edits.
6. Resolve missing owner approval and the planned versus actual green evidence filename.
7. Record which role and independence claims are reported rather than independently evidenced; finish review follow-up and verify the full privacy and style scan.
