# Spec to evidence

This repository shows a synthetic sales-order example built from written rules, tests, an independent review and a SQLite implementation. The review found all five rules weak; the suite grew from 5 tests to 20, then to 30 after a second review round. See [how we work](docs/how-we-work.md) or the [process page](docs/how-we-work.html).

Run the example with Python from the repository root:

```text
python examples/spec-driven-rule/run_tests.py
```

The runner prints. With a label it also saves evidence files and creates the `evidence/` folder if it is missing. To save output, pass a label: `python examples/spec-driven-rule/run_tests.py my-run` writes `evidence/my-run-tests.txt` and `evidence/my-run-trace.txt`.

- `examples/spec-driven-rule/`: rules, fixtures, tests, review and implementation.
- `evidence/`: saved test output, traces and notes.
- `docs/`: process page and diagram.
- `PLAN-repo-b-v0.md`: project plan.

The rules are draft and have no recorded owner approval. SQLite stands in for Fabric T-SQL; data is synthetic, with five rules and one engineer. Real silver rule IDs, scheduled runs, Fabric deployment and the planned whole-repository review are not covered.
