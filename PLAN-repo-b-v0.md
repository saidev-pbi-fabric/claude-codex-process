# Plan: Repo B v0 (the process repo), one worked spec-driven example

Home: this local folder, no remote, nothing pushed. Source of the idea: the spec-driven assessment in the build project (`docs/notes/spec-driven-assessment/`, not copied here).
Real project practice: build and review as a real project would. The example uses a small synthetic dataset and SQLite from the Python standard library so anyone can run it. A real build runs T-SQL in Fabric. This is a stated simplification.
Rules: no employer names, no IDs or workspace names, no real data, no em dashes, screenshots only for Fabric, never push.

## Step 1/5: Spec and failing tests (red)
Codex writes: `examples/spec-driven-rule/specs/` (rule IDs RULE-001 to RULE-005, owner-approved wording, plain), `fixtures/` (tiny synthetic CSV files, one deliberate bad row per rule), `tests/` (one test per rule ID, the rule ID in the test name), and a `run_tests` script. No implementation yet.
Done when:
- Every rule ID in `specs/` appears in at least one test name, and no test names an unknown ID. A trace script prints the rule-to-test table and exits non-zero on a gap.
- The test run fails for the right reason (implementation missing), and the output is saved to `evidence/01-red.txt`.
- Test count is stated: before 0, after N.

## Step 2/5: Independent spec-versus-test review
A separate read-only Codex run, with no builder context, reads only `specs/` and `tests/` and returns a verdict per rule: covered, weak, or missing, with a counter-example fixture for each weak one.
Done when:
- The review is saved to `reviews/01-spec-vs-tests.md` with one verdict line per rule ID.
- Each weak or missing verdict is fixed in the tests, or listed as an accepted limit with a reason.

## Step 3/5: Implementation (green)
Codex writes `transformations/` (SQL files run by a small loader script) until all tests pass. Tests are not weakened.
Done when:
- The full test run passes. Output saved to `evidence/02-green.txt`. Test count before and after is stated.
- The git diff shows no edit to a test file in this step, or each edit has a reason in the commit message.

## Step 4/5: Process page and diagram
A page `docs/how-we-work.html` (Cohere light theme, checked at 1366 px wide, no page-level horizontal scroll) and an Archify diagram `docs/diagrams/spec-to-evidence.archify.json` with HTML, SVG and PNG exports. Also `README.md` and `docs/how-we-work.md` (roles of Claude and Codex, the flow, the honest limits, what the course or this example simplifies).
Done when:
- The page opens in Edge and a screenshot is saved to `docs/proofs/`.
- Humanizer rules run on all prose. No em dash found by a search.
- The page says which parts are proven by saved evidence and which are only described.

## Step 5/5: Whole-repo independent review and local commit
A fresh Codex read-only review of the whole folder against these Done lines and the privacy rules. Claude reads the result, fixes real findings, then commits on branch `feature/v0-example`.
Done when:
- Review result read and each finding acted on or skipped with a reason.
- A search finds no employer name, GUID or email address other than the repo noreply author.
- Local commits exist. No remote, no push.

## Parked (not in v0)
- Rule IDs added to the real silver checks in the build project: waits until the report-page work there ends, and needs a separate yes.
- Generic copy of the lessons log and the cold-review prompts, after a privacy review.
