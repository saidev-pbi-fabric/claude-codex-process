"""Trace rules to tests. Requires Python; run python trace.py. Prints coverage and exits nonzero on gaps."""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
rules = set(re.findall(r"^## (RULE-\d{3})\s*$", (ROOT / "specs" / "RULES.md").read_text(encoding="utf-8"), re.MULTILINE))
tree = ast.parse((ROOT / "tests" / "test_rules.py").read_text(encoding="utf-8"))
mapping = {}
unnamed = []
for node in ast.walk(tree):
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
        numbers = re.findall(r"RULE_(\d{3})(?!\d)", node.name)
        if not numbers:
            unnamed.append(node.name)
        for number in numbers:
            mapping.setdefault("RULE-" + number, []).append(node.name)
print("Rule | Test methods")
print("-----|-------------")
for rule in sorted(rules | mapping.keys()):
    print(f"{rule} | {', '.join(sorted(mapping.get(rule, []))) or 'MISSING'}" + (" (UNKNOWN RULE)" if rule not in rules else ""))
insufficient = sorted(rule for rule in rules if len(mapping.get(rule, [])) < 3)
unknown = mapping.keys() - rules
if not rules or insufficient or unknown or unnamed:
    print(f"FAIL: fewer_than_three={insufficient}, unknown={sorted(unknown)}, unnamed={sorted(unnamed)}")
    sys.exit(1)
print("PASS: every rule has at least three tests and every test names known rules")
