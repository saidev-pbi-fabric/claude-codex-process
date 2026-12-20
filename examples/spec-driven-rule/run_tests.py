"""Run tests and trace. Requires Python; run python run_tests.py [label]. With a label, saves evidence/<label>-tests.txt and <label>-trace.txt; without one it only prints."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT.parents[1] / "evidence"
EVIDENCE.mkdir(parents=True, exist_ok=True)
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
tests = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py", "-v"], cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
trace = subprocess.run([sys.executable, str(ROOT / "trace.py")], cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
red_output = tests.stdout + f"Test exit code: {tests.returncode}\n"
trace_output = trace.stdout + f"Trace exit code: {trace.returncode}\n"
if len(sys.argv) > 1:
    label = sys.argv[1]
    (EVIDENCE / (label + "-tests.txt")).write_text(red_output, encoding="utf-8")
    (EVIDENCE / (label + "-trace.txt")).write_text(trace_output, encoding="utf-8")
print(red_output + "\n" + trace_output, end="")
sys.exit(1 if tests.returncode or trace.returncode else 0)
