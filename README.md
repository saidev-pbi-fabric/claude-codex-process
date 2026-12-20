# Spec to evidence

[![Tests](https://github.com/saidev-pbi-fabric/claude-codex-process/actions/workflows/tests.yml/badge.svg)](https://github.com/saidev-pbi-fabric/claude-codex-process/actions/workflows/tests.yml)

A small, runnable example of spec-driven data work. Five written business rules, tests written before the code, independent reviews, and saved proof at each step. Claude coordinated the work. Codex wrote the code and ran the reviews, each in a separate run.

Result: 38 passing tests, 19 of 20 deliberate code breaks caught by the tests, and three independent reviews that each found real gaps. The data is synthetic, and SQLite stands in for Fabric T-SQL.

![From a written rule to saved proof](docs/diagrams/spec-to-evidence.png)

Read the story first: [how we work](docs/how-we-work.md) or the [process page](docs/how-we-work.html).

## Run it

Python 3 with the standard library only. From the repository root:

```text
python examples/spec-driven-rule/run_tests.py
python examples/spec-driven-rule/mutation_check.py
```

The first command runs the tests and the rule-to-test trace. The second breaks the code in 20 small ways and checks that the tests notice. Add a label, for example `run_tests.py my-run`, to save the output as `evidence/my-run-tests.txt`. Reusing a label overwrites its files.

## What is here

- `examples/spec-driven-rule/`: the rules, fixtures, tests, reviews and implementation.
- `evidence/`: saved test runs, traces and notes, one file per step.
- `reviews/`: whole-repository reviews.
- `docs/`: the process page and the diagram.
- `.github/workflows/tests.yml`: runs both commands on Linux and Windows. The latest run passed on both systems.
- `PLAN-repo-b-v0.md`: the plan with a "done when" line per step.

## Provenance and limits

- The rules are approved for this example by delegation: the owner made one decision (zero quantity is rejected) and told Claude to choose the other five, on 2026-12-20. No separate owner sign-off of the final text exists.
- Who ran each step, and that each review had no builder context, is reported process. The commits show the work, not the sessions.
- The published history had local user-name paths, a tool receipt ID and a vendor email removed from text files. Test results were not edited. Images were not scanned for text.
- Not covered: scheduled runs, Fabric deployment, and a controlled reconciliation-mismatch test.
