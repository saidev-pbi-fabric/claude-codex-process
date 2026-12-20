# Spec to evidence

This repository shows a synthetic sales-order example built from written rules, tests, an independent review and a SQLite implementation. The review found all five rules weak; the suite grew from 5 tests to 20, then to 30 after a second review round, then to 34 with four edge-case tests, then to 38 after a mutation check found four missed breaks. See [how we work](docs/how-we-work.md) or the [process page](docs/how-we-work.html).

Run the example with Python from the repository root:

```text
python examples/spec-driven-rule/run_tests.py
```

The runner always creates the `evidence/` folder and prints the results. With a label it also saves evidence files. Reusing a label overwrites its files. To save output, pass a label: `python examples/spec-driven-rule/run_tests.py my-run` writes `evidence/my-run-tests.txt` and `evidence/my-run-trace.txt`.

- `examples/spec-driven-rule/`: rules, fixtures, tests, review and implementation.
- `evidence/`: saved test output, traces and notes.
- `docs/`: process page and diagram.
- `PLAN-repo-b-v0.md`: project plan.

The rules are approved for this example by delegation (owner decision 1 made, decisions 2 to 6 chosen by Claude on the owner's instruction, 2026-12-20). SQLite stands in for Fabric T-SQL; data is synthetic, with five rules and one owner (reported). Real silver rule IDs, scheduled runs, Fabric deployment and a controlled reconciliation-mismatch test are not covered.

## Mutation check

`python examples/spec-driven-rule/mutation_check.py` breaks the code in 20 small ways and runs the tests. Current result: 19 killed, 1 accepted survivor (the reconciliation failure branch). The workflow in `.github/workflows/tests.yml` runs both scripts on Linux and Windows after a push; it has not run yet.

## Before publishing

Roles and review independence are reported process, not proven by the commits. Git history still holds original local paths in early evidence files, so rewrite or rebuild history before any push. There is no separate owner sign-off of the final rules text.
