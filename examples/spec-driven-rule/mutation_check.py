"""Mutation check: break the implementation on purpose and make sure the tests notice.

What: copies this example to a temp folder, applies one small change (a "mutant") at a time to the SQL or loader,
runs the unit tests, and reports whether the tests failed (mutant killed) or still passed (mutant survived).
Prerequisites: Python 3 standard library only. Run from this folder: python mutation_check.py [label]
Expected output: a baseline PASS line, one KILLED or SURVIVED line per mutant, and a summary. With a label, the
same text is saved to evidence/<label>.txt. A survivor means a test is missing, or the mutant is equivalent
(same behaviour), or the branch is an accepted limit; each survivor must be explained in the evidence notes.
Exit code: 0 when every mutant is killed or listed in ACCEPTED_SURVIVORS, 1 otherwise.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRIM = "char(9)||char(10)||' '"

# (id, file, old text, new text, note)
MUTANTS = [
    ("M01", "transformations/03_duplicates.sql", "updated_at DESC", "updated_at ASC", "keep the earliest row instead of the latest"),
    ("M02", "transformations/03_duplicates.sql", "input_order DESC", "input_order ASC", "tie-break: first row wins instead of last"),
    ("M03", "transformations/02_required_timestamp.sql", "OR quantity = ''", "", "blank quantity no longer counts as missing"),
    ("M04", "transformations/02_required_timestamp.sql", "OR updated_at = ''", "", "blank timestamp no longer counts as missing"),
    ("M05", "transformations/02_required_timestamp.sql", "length(updated_at) != 20", "length(updated_at) != 21", "timestamp length check broken"),
    ("M06", "transformations/02_required_timestamp.sql", "> 23", "> 24", "hour 24 accepted"),
    ("M07", "transformations/02_required_timestamp.sql", "> 59", "> 60", "minute or second 60 accepted"),
    ("M08", "transformations/02_required_timestamp.sql", TRIM, "' '", "tab and newline no longer trimmed"),
    ("M09", "transformations/04_validate.sql", "'ZERO_QTY'", "'NEGATIVE_QTY'", "zero quantity gets the wrong reason"),
    ("M10", "transformations/04_validate.sql", "'2147483647'", "'2147483648'", "quantity maximum moved up by one"),
    ("M11", "transformations/04_validate.sql", "> 10", "> 11", "length limit on quantity moved"),
    ("M12", "transformations/04_validate.sql", "'RULE-004' ELSE", "'RULE-001' ELSE", "unknown customer reported under the wrong rule"),
    ("M13", "transformations/04_validate.sql", "WHEN NOT EXISTS", "WHEN EXISTS", "customer check inverted"),
    ("M14", "transformations/04_validate.sql", TRIM, "' '", "customer lookup no longer trims tab and newline"),
    ("M15", "transformations/05_load_reconcile.sql", "WHERE NOT known_category", "WHERE known_category", "warning count inverted"),
    ("M16", "transformations/05_load_reconcile.sql", "'Unmapped'", "'Other'", "wrong name for unknown categories"),
    ("M17", "transformations/05_load_reconcile.sql", "selection_rank > 1", "selection_rank >= 1", "superseded count includes kept rows"),
    ("M18", "transformations/05_load_reconcile.sql", TRIM, "' '", "category lookup no longer trims tab and newline"),
    ("M19", "transformations/load.py", "counts[0] + counts[1] + counts[2] !=", "counts[0] + counts[1] !=", "reconciliation ignores superseded rows"),
    ("M20", "transformations/load.py", 'raise RuntimeError("Load reconciliation failed")', "pass", "reconciliation failure is swallowed"),
]
# Survivors we accept, with the reason (see specs/RULES.md "Accepted limit").
ACCEPTED_SURVIVORS = {
    "M20": "no input can create a reconciliation mismatch, so the failure branch is not exercised by input-level tests",
}


def run_tests(folder):
    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"],
                          cwd=folder, capture_output=True, text=True, timeout=300)
    return proc.returncode


def main():
    out = []

    def say(line):
        out.append(line)
        print(line)

    killed = survived_bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "base"
        shutil.copytree(HERE, base, ignore=shutil.ignore_patterns("__pycache__", "mutation_check.py"))
        if run_tests(base) != 0:
            say("BASELINE FAIL: the tests do not pass on unmodified code; stop.")
            return 2
        say("BASELINE PASS: all tests pass on unmodified code.")
        for mid, rel, old, new, note in MUTANTS:
            work = Path(tmp) / mid
            shutil.copytree(base, work)
            target = work / rel
            text = target.read_text(encoding="utf-8")
            if old not in text:
                say(f"{mid} SKIPPED: text not found in {rel} (mutant out of date)")
                survived_bad += 1
                continue
            target.write_text(text.replace(old, new), encoding="utf-8", newline="")
            if run_tests(work) != 0:
                killed += 1
                say(f"{mid} KILLED: {note}")
            elif mid in ACCEPTED_SURVIVORS:
                say(f"{mid} SURVIVED (accepted limit): {note}; {ACCEPTED_SURVIVORS[mid]}")
            else:
                survived_bad += 1
                say(f"{mid} SURVIVED: {note}  <- add a test for this")
    say(f"SUMMARY: {len(MUTANTS)} mutants, {killed} killed, {len(ACCEPTED_SURVIVORS)} accepted survivors listed, {survived_bad} unexplained.")
    if len(sys.argv) > 1:
        evidence = HERE.parents[1] / "evidence"
        evidence.mkdir(parents=True, exist_ok=True)
        (evidence / (sys.argv[1] + ".txt")).write_text("\n".join(out) + "\n", encoding="utf-8")
    return 1 if survived_bad else 0


if __name__ == "__main__":
    sys.exit(main())
