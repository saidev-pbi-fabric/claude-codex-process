"""Test sales rules. Requires Python and the future loader; run via run_tests.py. Expects passing tests after implementation."""
import csv
import sqlite3
from contextlib import closing
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
STAMP = "2025-01-07T10:00:00Z"
LATER = "2025-01-08T10:00:00Z"


def order(oid="O7", customer="C1", category="Books", quantity="1", stamp=STAMP):
    return (oid, customer, category, quantity, stamp)


def reject(oid, rule, reason):
    return {"order_id": oid, "rule": rule, "reason": reason}


class SalesRulesTests(unittest.TestCase):
    def setUp(self):
        from transformations.load import run
        self.run_loader = run
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.sequence = 0

    def check_case(self, orders, expected, rejects=(), superseded=0, warnings=0, customers=(("C1", "Ada"), ("C2", "Bo")), categories=(("Books",), ("Home",)), smoke=False):
        self.sequence += 1
        fixture = self.base / str(self.sequence)
        fixture.mkdir()
        if smoke:
            for source in (ROOT / "fixtures").glob("*.csv"):
                (fixture / source.name).write_bytes(source.read_bytes())
        else:
            for name, header, rows in (("orders", ("order_id", "customer_id", "category", "quantity", "updated_at"), orders), ("customers", ("customer_id", "name"), customers), ("categories", ("category",), categories)):
                with (fixture / (name + ".csv")).open("w", newline="", encoding="utf-8") as target:
                    writer = csv.writer(target)
                    writer.writerow(header)
                    writer.writerows(rows)
        db_path = fixture / "output.db"
        result = self.run_loader(fixture, db_path)
        with closing(sqlite3.connect(db_path)) as db:
            actual = db.execute("SELECT order_id, customer_id, category, quantity, updated_at FROM orders ORDER BY order_id").fetchall()
        self.assertEqual(actual, sorted(expected))
        self.assertEqual(result, {"loaded": len(expected), "rejected": len(rejects), "superseded": superseded, "warnings": warnings, "rejects": list(rejects)})

    def test_RULE_002_hour_boundary(self):
        self.check_case([order(stamp="2025-01-07T24:00:00Z")], [],
                        [reject("O7", "RULE-002", "INVALID_TIMESTAMP")])
        valid = "2025-01-07T23:00:00Z"
        self.check_case([order(stamp=valid)], [("O7", "C1", "Books", 1, valid)])

    def test_RULE_002_minute_and_second_boundaries(self):
        for stamp in ("2025-01-07T10:60:00Z", "2025-01-07T10:00:60Z"):
            with self.subTest(stamp=stamp):
                self.check_case([order(stamp=stamp)], [],
                                [reject("O7", "RULE-002", "INVALID_TIMESTAMP")])
        valid = "2025-01-07T10:59:59Z"
        self.check_case([order(stamp=valid)], [("O7", "C1", "Books", 1, valid)])

    def test_RULE_001_RULE_002_order_fields_trim_tabs_and_newlines(self):
        for whitespace in ("\t", "\n"):
            for index in range(5):
                with self.subTest(whitespace=repr(whitespace), index=index):
                    row = list(order())
                    row[index] = whitespace + row[index] + whitespace
                    self.check_case([row], [("O7", "C1", "Books", 1, STAMP)])

    def test_RULE_001_eleven_digit_quantities_rejected(self):
        for quantity in ("99999999999", "21474836480"):
            with self.subTest(quantity=quantity):
                self.check_case([order(quantity=quantity)], [],
                                [reject("O7", "RULE-001", "INVALID_QTY")])
        self.check_case([order(quantity="2147483647")],
                        [("O7", "C1", "Books", 2147483647, STAMP)])

    def test_RULE_001_leading_zeros_at_maximum(self):
        self.check_case([order(quantity="0002147483647")], [("O7", "C1", "Books", 2147483647, STAMP)])

    def test_RULE_002_valid_and_invalid_leap_days(self):
        valid = "2024-02-29T10:00:00Z"
        invalid = "2025-02-29T10:00:00Z"
        self.check_case([order(stamp=valid)], [("O7", "C1", "Books", 1, valid)])
        self.check_case([order(stamp=invalid)], [], [reject("O7", "RULE-002", "INVALID_TIMESTAMP")])

    def test_RULE_003_known_unmapped_category_has_no_warning(self):
        self.check_case([order(category="Unmapped")], [("O7", "C1", "Unmapped", 1, STAMP)], categories=(("Books",), ("Unmapped",)))

    def test_RULE_004_single_order_with_second_lookup_customer(self):
        self.check_case([order(customer="C2")], [("O7", "C2", "Books", 1, STAMP)], customers=(("C1", "Ada"), ("C2", "Bo")))

    def test_RULE_001_negative_O7_counterexample(self):
        self.check_case([order(quantity="-1")], [], [reject("O7", "RULE-001", "NEGATIVE_QTY")])

    def test_RULE_001_zero_quantity(self):
        self.check_case([order(quantity="0")], [], [reject("O7", "RULE-001", "ZERO_QTY")])

    def test_RULE_001_malformed_quantity(self):
        for value in ("1.5", "abc", "+1"):
            with self.subTest(value=value):
                self.check_case([order(quantity=value)], [], [reject("O7", "RULE-001", "INVALID_QTY")])

    def test_RULE_001_missing_fields(self):
        for index in range(5):
            row = list(order())
            row[index] = " "
            with self.subTest(index=index):
                self.check_case([row], [], [reject("" if index == 0 else "O7", "RULE-001", "MISSING_FIELD")])
        self.check_case([order()[:-1]], [], [reject("O7", "RULE-001", "MISSING_FIELD")])

    def test_RULE_002_latest_wins_both_file_orders(self):
        old, new = order(quantity="1"), order(quantity="2", stamp=LATER)
        for rows in ([old, new], [new, old]):
            with self.subTest(rows=rows):
                self.check_case(rows, [("O7", "C1", "Books", 2, LATER)], superseded=1)

    def test_RULE_002_equal_timestamp_O7_counterexample(self):
        self.check_case([order(quantity="1"), order(quantity="2")], [("O7", "C1", "Books", 2, STAMP)], superseded=1)

    def test_RULE_002_three_duplicates(self):
        self.check_case([order(quantity="1"), order(quantity="2", stamp=LATER), order(quantity="3")], [("O7", "C1", "Books", 2, LATER)], superseded=2)

    def test_RULE_002_invalid_latest_O8_counterexample(self):
        self.check_case([order("O8"), order("O8", quantity="-1", stamp=LATER)], [], [reject("O8", "RULE-001", "NEGATIVE_QTY")], superseded=1)

    def test_RULE_002_invalid_timestamp_and_no_date_boundaries(self):
        for stamp in ("2025-01-07T10:00:00+00:00", "2025-01-07T10:00:00.0Z", "2025-02-30T10:00:00Z"):
            with self.subTest(stamp=stamp):
                self.check_case([order(stamp=stamp)], [], [reject("O7", "RULE-002", "INVALID_TIMESTAMP")])
        self.check_case([order(stamp="2099-01-01T00:00:00Z")], [("O7", "C1", "Books", 1, "2099-01-01T00:00:00Z")])

    def test_RULE_003_multiple_unknown_categories(self):
        self.check_case([order(category="Toys"), order("O8", category="Other")], [("O7", "C1", "Unmapped", 1, STAMP), ("O8", "C1", "Unmapped", 1, STAMP)], warnings=2)

    def test_RULE_003_unknown_rejected_O7_O8_counterexample(self):
        self.check_case([order(category="Toys"), order("O8", customer="C9", category="Toys")], [("O7", "C1", "Unmapped", 1, STAMP)], [reject("O8", "RULE-004", "UNKNOWN_CUSTOMER")], warnings=1)

    def test_RULE_003_known_categories_case_and_trim(self):
        self.check_case([order(" O7 ", " C1 ", " Books ", " 2 ", " " + STAMP + " "), order("O8", category="books")], [("O7", "C1", "Books", 2, STAMP), ("O8", "C1", "Unmapped", 1, STAMP)], warnings=1)

    def test_RULE_004_unknown_customer_O7_counterexample(self):
        self.check_case([order(customer="C8")], [], [reject("O7", "RULE-004", "UNKNOWN_CUSTOMER")])

    def test_RULE_004_multiple_unknown_customers(self):
        self.check_case([order(customer="C8"), order("O8", customer="C9")], [], [reject("O7", "RULE-004", "UNKNOWN_CUSTOMER"), reject("O8", "RULE-004", "UNKNOWN_CUSTOMER")])

    def test_RULE_004_customer_case_sensitive(self):
        self.check_case([order(customer="c1")], [], [reject("O7", "RULE-004", "UNKNOWN_CUSTOMER")])

    def test_RULE_002_RULE_004_order_ids_case_sensitive(self):
        self.check_case([order("O7"), order("o7", customer="C2")], [("O7", "C1", "Books", 1, STAMP), ("o7", "C2", "Books", 1, STAMP)])

    def test_RULE_005_empty_orders(self):
        self.check_case([], [])

    def test_RULE_005_added_valid_O7_counterexample(self):
        with (ROOT / "fixtures" / "orders.csv").open(newline="", encoding="utf-8") as source:
            rows = list(csv.reader(source))[1:] + [order()]
        self.check_case(rows, [("O1", "C1", "Books", 3, "2025-01-01T09:00:00Z"), ("O3", "C2", "Books", 4, "2025-01-03T10:00:00Z"), ("O4", "C1", "Unmapped", 2, "2025-01-04T10:00:00Z"), ("O7", "C1", "Books", 1, STAMP)], [reject("O2", "RULE-001", "NEGATIVE_QTY"), reject("O5", "RULE-004", "UNKNOWN_CUSTOMER"), reject("O6", "RULE-001", "ZERO_QTY")], superseded=1, warnings=1)

    def test_RULE_001_RULE_002_RULE_003_RULE_004_RULE_005_original_fixture_smoke(self):
        self.check_case([], [("O1", "C1", "Books", 3, "2025-01-01T09:00:00Z"), ("O3", "C2", "Books", 4, "2025-01-03T10:00:00Z"), ("O4", "C1", "Unmapped", 2, "2025-01-04T10:00:00Z")], [reject("O2", "RULE-001", "NEGATIVE_QTY"), reject("O5", "RULE-004", "UNKNOWN_CUSTOMER"), reject("O6", "RULE-001", "ZERO_QTY")], superseded=1, warnings=1, smoke=True)

    def test_RULE_005_reconciliation_varied_input_size(self):
        for size in (0, 1, 4, 9):
            with self.subTest(size=size):
                rows = [order("O" + str(i)) for i in range(size)]
                expected = [(row[0], "C1", "Books", 1, STAMP) for row in rows]
                self.check_case(rows, expected)

    def test_RULE_001_RULE_002_RULE_004_combined_defect_precedence(self):
        cases = (
            (order(category='', stamp='bad'), 'RULE-001', 'MISSING_FIELD'),
            (order(category='', quantity='bad'), 'RULE-001', 'MISSING_FIELD'),
            (order(category='', quantity='-1'), 'RULE-001', 'MISSING_FIELD'),
            (order(category='', quantity='0'), 'RULE-001', 'MISSING_FIELD'),
            (order(category='', customer='C9'), 'RULE-001', 'MISSING_FIELD'),
            (order(stamp='bad', quantity='bad'), 'RULE-002', 'INVALID_TIMESTAMP'),
            (order(stamp='bad', quantity='-1'), 'RULE-002', 'INVALID_TIMESTAMP'),
            (order(stamp='bad', quantity='0'), 'RULE-002', 'INVALID_TIMESTAMP'),
            (order(stamp='bad', customer='C9'), 'RULE-002', 'INVALID_TIMESTAMP'),
            (order(quantity='bad', customer='C9'), 'RULE-001', 'INVALID_QTY'),
            (order(quantity='-1', customer='C9'), 'RULE-001', 'NEGATIVE_QTY'),
            (order(quantity='0', customer='C9'), 'RULE-001', 'ZERO_QTY'),
            (order(quantity='2147483648', customer='C9'), 'RULE-001', 'INVALID_QTY'),
        )
        for row, rule, reason in cases:
            with self.subTest(row=row, reason=reason):
                self.check_case([row], [], [reject('O7', rule, reason)])

    def test_RULE_001_maximum_quantity_loads(self):
        self.check_case([order(quantity='2147483647')], [('O7', 'C1', 'Books', 2147483647, STAMP)])

    def test_RULE_001_above_maximum_quantity_rejected(self):
        self.check_case([order(quantity='2147483648')], [], [reject('O7', 'RULE-001', 'INVALID_QTY')])

    def test_RULE_002_invalid_later_duplicate_rejected_older_valid_loads(self):
        self.check_case([order(), order(stamp='2025-01-09T10:00:00+00:00')],
                        [('O7', 'C1', 'Books', 1, STAMP)],
                        [reject('O7', 'RULE-002', 'INVALID_TIMESTAMP')])

    def test_RULE_003_superseded_unknown_category_has_no_warning(self):
        self.check_case([order(category='Toys'), order(stamp=LATER)],
                        [('O7', 'C1', 'Books', 1, LATER)], superseded=1)

    def test_RULE_003_padded_category_lookup_matches(self):
        self.check_case([order(category=' Books ')], [('O7', 'C1', 'Books', 1, STAMP)],
                        categories=((' \tBooks\n ',),))

    def test_RULE_004_padded_customer_lookup_matches(self):
        self.check_case([order(customer=' C1 ')], [('O7', 'C1', 'Books', 1, STAMP)],
                        customers=((' \tC1\n ', 'Ada'),))

    def test_RULE_004_nonbreaking_space_in_customer_is_not_trimmed(self):
        self.check_case([order(customer='\u00a0C1\u00a0')], [],
                        [reject('O7', 'RULE-004', 'UNKNOWN_CUSTOMER')])

    def test_RULE_004_other_ascii_whitespace_is_not_trimmed(self):
        for whitespace in ('\r', '\v', '\f'):
            with self.subTest(whitespace=repr(whitespace)):
                self.check_case([order(customer=whitespace + 'C1' + whitespace)], [],
                                [reject('O7', 'RULE-004', 'UNKNOWN_CUSTOMER')])

    def test_RULE_001_RULE_002_RULE_004_rejects_remain_in_input_order(self):
        self.check_case([order('O1', customer='C9'), order('O2', stamp='bad'),
                         order('O3', quantity='0')], [],
                        [reject('O1', 'RULE-004', 'UNKNOWN_CUSTOMER'),
                         reject('O2', 'RULE-002', 'INVALID_TIMESTAMP'),
                         reject('O3', 'RULE-001', 'ZERO_QTY')])


if __name__ == "__main__":
    unittest.main()
