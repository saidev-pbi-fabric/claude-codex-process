# Claude and Codex together

[![Tests](https://github.com/saidev-pbi-fabric/claude-codex-process/actions/workflows/tests.yml/badge.svg)](https://github.com/saidev-pbi-fabric/claude-codex-process/actions/workflows/tests.yml)

**Claude drives. Codex writes the code.** This repository shows a simple way to work with both tools on data engineering, with a small example you can run.

## The roles

- **Claude** plans the work, splits it into steps, writes a short brief for each step and checks the results.
- **Codex** writes the tests, the code and the reviews. Each review runs in a fresh Codex run that has not seen how the code was built.
- **You** write the rules in plain words and approve them.

## The loop

<img src="docs/claude-codex-loop.png" alt="The loop: write the rule, write tests first, write the code, run the tests, fresh review, save the proof">

1. You write a rule in plain words, for example "a quantity of zero is rejected".
2. Codex writes tests for the rule first. The tests fail, because no code exists yet.
3. Codex writes the code until the tests pass.
4. Claude runs the tests itself. Codex does not mark its own work as done.
5. A fresh Codex run reviews the work. If it finds gaps, the loop goes back to the tests.
6. You save the proof: the test output and the review notes.

## Three habits

- Never let the builder review its own work.
- Run the tests yourself, on your own machine.
- Save proof for every step. A claim without a saved file does not count.

## What a rule looks like

The loop starts from a written rule, and the rules decide what the tests check. Each rule in this example has five parts: a statement, why it matters, a severity (stop or warn), the expected behaviour and a worked example. Each rule has an ID, so a test, a review and a saved proof can all point to it.

- `RULE-001`: reject a row with a missing field, a bad quantity, or a quantity of zero or less.
- `RULE-002`: reject a bad timestamp, and keep only the latest row for a repeated order ID.
- `RULE-003`: a category outside the list loads as `Unmapped` and gives a warning.
- `RULE-004`: reject an order from an unknown customer.
- `RULE-005`: count every input row once: input = loaded + rejected + superseded.

The full text is in [`specs/RULES.md`](examples/spec-driven-rule/specs/RULES.md).

## The example

The folder `examples/spec-driven-rule/` applies the loop to five rules for loading sales orders. The data is synthetic, and SQLite stands in for Fabric T-SQL.

Result: 38 passing tests, and 19 of 20 deliberate code breaks caught by the tests. Three independent reviews each found real gaps. The one break that survived is explained in the notes.

Python 3 with the standard library only. From the repository root:

```text
python examples/spec-driven-rule/run_tests.py
python examples/spec-driven-rule/mutation_check.py
```

The first command runs the tests. The second breaks the code in 20 small ways and checks that the tests notice. Both run on Linux and Windows in CI.

## What is here

- `examples/spec-driven-rule/`: the rules, tests, code and reviews.
- `evidence/`: saved test runs and notes, one file per step.
- `reviews/`: reviews of the whole repository.
- `docs/how-we-work.md`: the long story, step by step.
- `PLAN-repo-b-v0.md`: the plan, with a "done when" line per step.

## Limits

- The rules were approved by delegation, not by a separate owner sign-off.
- Who ran each step is reported process. The commits show the work, not the sessions.
- Not covered: scheduled runs, Fabric deployment, and a controlled test of a failed reconciliation.
- Published history had local paths, a tool receipt ID and a vendor email removed from text files. Test results were not edited.

Licensed under MIT.
