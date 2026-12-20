"""Trace rule headings to unittest methods. Requires Python; run python trace.py. Prints a table and exits nonzero on gaps."""

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
rules = set(re.findall(r"^## (RULE-\d{3})\s*$", (ROOT / "specs" / "RULES.md").read_text(encoding="utf-8"), re.MULTILINE))
tree = ast.parse((ROOT / "tests" / "test_rules.py").read_text(encoding="utf-8"))
mapping = {}
for node in ast.walk(tree):
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
        for number in re.findall(r"RULE_(\d{3})(?!\d)", node.name):
            mapping.setdefault("RULE-" + number, []).append(node.name)

print("Rule | Test methods")
print("-----|-------------")
for rule in sorted(rules | mapping.keys()):
    print(f"{rule} | {', '.join(sorted(mapping.get(rule, []))) or 'MISSING'}" + (" (UNKNOWN RULE)" if rule not in rules else ""))
missing = rules - mapping.keys()
unknown = mapping.keys() - rules
if not rules or missing or unknown:
    print(f"FAIL: missing={sorted(missing)}, unknown={sorted(unknown)}, rule_count={len(rules)}")
    sys.exit(1)
print("PASS: every rule has a test and every named rule is known")
