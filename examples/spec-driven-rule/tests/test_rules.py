"""Test the sales rules. Requires Python and the future loader; run via run_tests.py. Expects five passing tests after implementation."""

import csv
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class SalesRulesTests(unittest.TestCase):
    def setUp(self):
        from transformations.load import run

        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db_path = Path(self.temp.name) / "orders.db"
        self.result = run(ROOT / "fixtures", self.db_path)
        with sqlite3.connect(self.db_path) as db:
            self.rows = db.execute(
                "SELECT order_id, customer_id, category, quantity, updated_at FROM orders ORDER BY order_id"
            ).fetchall()

    def test_RULE_001_negative_quantity_is_rejected(self):
        self.assertNotIn("O2", [row[0] for row in self.rows])
        self.assertEqual(self.result["rejected"], 3)
        self.assertIn(("O6", "C2", "Home", 0, "2025-01-06T10:00:00Z"), self.rows)

    def test_RULE_002_latest_duplicate_is_kept(self):
        self.assertEqual([row for row in self.rows if row[0] == "O3"],
                         [("O3", "C2", "Books", 4, "2025-01-03T10:00:00Z")])
        self.assertEqual(self.result["rejected"], 3)

    def test_RULE_003_unknown_category_is_mapped_and_warned(self):
        self.assertIn(("O4", "C1", "Unmapped", 2, "2025-01-04T10:00:00Z"), self.rows)
        self.assertEqual(self.result["warnings"], 1)
        self.assertIn(("O1", "C1", "Books", 3, "2025-01-01T09:00:00Z"), self.rows)

    def test_RULE_004_unknown_customer_is_rejected(self):
        self.assertNotIn("O5", [row[0] for row in self.rows])
        self.assertEqual(self.result["rejected"], 3)

    def test_RULE_005_all_input_rows_are_accounted_for(self):
        with (ROOT / "fixtures" / "orders.csv").open(newline="", encoding="utf-8") as source:
            input_count = sum(1 for _ in csv.DictReader(source))
        self.assertEqual(input_count, 7)
        self.assertEqual(self.result["loaded"], 4)
        self.assertEqual(self.result["rejected"], 3)
        self.assertEqual(self.result["loaded"], len(self.rows))
        self.assertEqual(input_count, self.result["loaded"] + self.result["rejected"])


if __name__ == "__main__":
    unittest.main()
