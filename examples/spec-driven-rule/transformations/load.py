"""Load sales CSV files using SQLite as a stand-in for Fabric T-SQL.

Requires Python's standard library and the three input CSV files. Call
run(fixture_dir, db_path); it writes the orders table and returns load counts.
"""
import csv
import sqlite3
from contextlib import closing
from pathlib import Path


def run(fixture_dir, db_path):
    fixture_dir = Path(fixture_dir)
    sql_dir = Path(__file__).resolve().parent
    with closing(sqlite3.connect(db_path)) as db:
        db.executescript((sql_dir / "01_stage.sql").read_text(encoding="utf-8"))
        for name, columns in (
            ("orders", ("order_id", "customer_id", "category", "quantity", "updated_at")),
            ("customers", ("customer_id",)),
            ("categories", ("category",)),
        ):
            with (fixture_dir / (name + ".csv")).open(encoding="utf-8-sig", newline="") as source:
                rows = csv.DictReader(source)
                placeholders = ", ".join("?" for _ in columns)
                db.executemany(
                    f"INSERT INTO raw_{name} ({', '.join(columns)}) VALUES ({placeholders})",
                    (tuple(row.get(column) for column in columns) for row in rows),
                )
        for sql_file in sorted(sql_dir.glob("[0-9][0-9]_*.sql")):
            if sql_file.name != "01_stage.sql":
                db.executescript(sql_file.read_text(encoding="utf-8"))
        counts = db.execute("SELECT loaded, rejected, superseded, warnings FROM load_counts").fetchone()
        rejects = [dict(zip(("order_id", "rule", "reason"), row)) for row in db.execute(
            "SELECT order_id, rule, reason FROM rejects ORDER BY input_order"
        )]
        if counts[0] + counts[1] + counts[2] != db.execute("SELECT COUNT(*) FROM raw_orders").fetchone()[0] or counts[1] != len(rejects):
            raise RuntimeError("Load reconciliation failed")
        return dict(zip(("loaded", "rejected", "superseded", "warnings", "rejects"), (*counts, rejects)))
