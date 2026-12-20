# How we work

A small, runnable example of spec-driven data work: five written business rules, tests written before the code, independent reviews, and saved proof at each step. Claude coordinated the work. Codex wrote the code and ran the reviews, each in a separate run. Result: 38 passing tests, 19 of 20 deliberate code breaks caught by the tests, and three independent reviews that each found real gaps. The data is synthetic, and SQLite stands in for Fabric T-SQL. Read the [rules](../examples/spec-driven-rule/specs/RULES.md).

## Timeline of the test count

The review found every rule weakly tested. The suite grew from 5 tests to 20 after the first review and to 30 after a second, whole-repository review. All 30 pass in the saved green run. A third round added four edge-case tests that passed at once, so 34 tests pass (saved as round3-tests.txt). They guard against wrong implementations; they did not fix a defect. A mutation check then broke the code on purpose in 20 ways. The first run found 4 breaks the tests missed. Four tests were added (38 tests now), and the second run killed 19 of 20. The one survivor is the reconciliation failure branch, an accepted limit. The rules are approved for this example by delegation: the owner made one decision and told Claude to choose five.

## The flow

The intended flow is owner-approved rules, tests first and a red run, an independent review, stronger tests and another red run, implementation and a green run, saved evidence, then a whole-repository review. Approval was by delegation, on 2026-12-20. The hardened red run and the green run are saved as separate files.

[Diagram source](diagrams/spec-to-evidence.archify.json)

## Roles

Claude briefs the work, runs and checks results, and makes local commits. Codex writes the example and reviews it in a separate run. A fresh review has no builder context. Two whole-repository reviews ran: [reviews/04](../reviews/04-whole-repo-review.md) and [reviews/05](../reviews/05-round2-review.md).

## What the review changed

The [independent review](../examples/spec-driven-rule/reviews/01-spec-vs-tests.md) marked all five rules weak. It found that a loader returning constant rows and counts could pass the original suite without reading the input. The [review actions](../examples/spec-driven-rule/reviews/02-review-actions.md) map counterexamples to stronger tests. The suite grew from 5 tests to 20, then to 30 after the whole-repository review (rule precedence, a quantity limit, whitespace); the [trace](../evidence/02-trace.txt) maps each rule to tests.

## A stumble

The test helper left a SQLite file open on Windows, so cleanup failed when the implementation first ran. The helper was fixed without changing assertions. Codex's sandbox could not run tests using temporary folders, so Claude ran them. See [test doubts](../evidence/03-test-doubts.md).

## Proven by saved evidence

- [01-combined.txt](../evidence/01-combined.txt): original red run and trace.
- [01-red.txt](../evidence/01-red.txt): original tests fail because the loader is missing.
- [01-trace.txt](../evidence/01-trace.txt): original rule-to-test trace.
- [02-red-hardened.txt](../evidence/02-red-hardened.txt): the hardened run, 20 tests, all red because the loader was missing.
- [02-trace.txt](../evidence/02-trace.txt): rule-to-test trace for the 20-test stage. The 30-test trace is `round2-green-trace.txt`.
- [03-frozen-tests.txt](../evidence/03-frozen-tests.txt): diff summary of specs, tests and fixtures after hardening. The full diff is in git (the Step 3 commit). It shows one change, the SQLite helper fix: two lines added, one removed.
- [03-green.txt](../evidence/03-green.txt): 20 tests pass.
- [round2-red-tests.txt](../evidence/round2-red-tests.txt): 30 tests, five assertions fail on real gaps.
- [round2-green-tests.txt](../evidence/round2-green-tests.txt): 30 tests pass.
- [round3-tests.txt](../evidence/round3-tests.txt): 34 tests pass.
- [mutation-check-first-run.txt](../evidence/mutation-check-first-run.txt): 4 survivors, transcribed from the console.
- [mutation-check.txt](../evidence/mutation-check.txt): 19 of 20 killed, 1 accepted.
- [03-test-doubts.md](../evidence/03-test-doubts.md): records the helper change and sandbox limit.
- [04-page-check.txt](../evidence/04-page-check.txt): Edge viewport and page widths.

## Described only

- Owner approval of the rules was by delegation. No separate sign-off of the final text exists.
- From the latest review (`reviews/05-round2-review.md`) the edge-case tests are now added. No item from that review is open. The test workflow has not run yet.
- The Linux and Windows test workflow (`.github/workflows/tests.yml`) has not run yet. It runs after a push.
- Who ran each step, and that each review had no builder context, is reported process. Git shows the commits, not the sessions.
- Local user-name paths in saved output were replaced with a placeholder after review. Test results were not edited. Once, a rerun overwrote the hardened red file; it was restored from git.
- Scheduled runs and Fabric deployment are not shown.

## Glossary

- **Rule ID**: a label such as RULE-003 that ties a written rule to its tests.
- **Red run, green run**: a test run that fails because the code is missing (red), then one that passes (green).
- **Independent review**: a separate run that reads only the spec and the tests and tries to find a wrong implementation that still passes.
- **Mutation check**: a script that breaks the code on purpose and checks that at least one test fails for each break.
- **Superseded row**: an older copy of a repeated order. It is counted, but it is not an error.
- **Reconciliation**: the check that input rows equal loaded plus rejected plus superseded rows.
- **Delegation**: the owner told Claude to choose a decision. It is recorded as such, not as a sign-off.

## Limits

The data is synthetic. SQLite stands in for Fabric T-SQL. The example has five rules and one owner. Real silver rule IDs, scheduled runs and Fabric deployment are not covered.
