#!/usr/bin/env python3
"""
csv_to_sqlite.py

Reads a CSV file with simulation-run data and loads it into a SQLite
database file called results.sql, storing each row in a table named
'simrun'.

Usage:
    python csv_to_sqlite.py <path_to_csv_file>

Expected CSV columns (first line = header):
    steps, consensus, max_strikes, bad_robot, bad_charger,
    delivered_count, containment_step, falsely_accused,
    false_report_accepted, failed_charger_visits
"""

import csv
import sqlite3
import sys
import os

TABLE_NAME = "simrun"

# Column names, in the expected order, along with the SQLite type used
# to store them. Everything is stored as INTEGER except 'consensus',
# which may be a non-integer (e.g. a float or descriptive value) -- if you
# know for certain it's numeric feel free to change this to INTEGER/REAL.
COLUMNS = [
    ("steps", "INTEGER"),
    ("consensus", "INTEGER"),
    ("max_strikes", "INTEGER"),
    ("bad_robot", "INTEGER"),
    ("bad_charger", "INTEGER"),
    ("delivered_count", "INTEGER"),
    ("containment_step", "INTEGER"),
    ("falsely_accused", "INTEGER"),
    ("false_report_accepted", "INTEGER"),
    ("failed_charger_visits", "INTEGER")
]

COLUMN_NAMES = [c[0] for c in COLUMNS]


def create_table(conn):
    """Create the simrun table if it doesn't already exist."""
    columns_sql = ",\n    ".join(f"{name} {sqltype}" for name, sqltype in COLUMNS)
    create_sql = f"""
    CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
        {columns_sql}
    );
    """
    conn.execute(create_sql)
    conn.commit()


def load_csv(conn, csv_path):
    """Read the CSV file and insert each row into the simrun table."""
    placeholders = ", ".join("?" for _ in COLUMN_NAMES)
    insert_sql = f"INSERT INTO {TABLE_NAME} ({', '.join(COLUMN_NAMES)}) VALUES ({placeholders})"

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows_inserted = 0
        for row in reader:
            values = [row[col] for col in COLUMN_NAMES]
            conn.execute(insert_sql, values)
            rows_inserted += 1

    conn.commit()
    return rows_inserted


def import_csv(csv_path):    
    csv_dir = os.path.dirname(csv_path)
    csv_basename = os.path.splitext(os.path.basename(csv_path))[0]
    db_path = os.path.join(csv_dir, csv_basename + ".sqlite")
    conn = sqlite3.connect(db_path)
    try:
        create_table(conn)
        rows_inserted = load_csv(conn, csv_path)
        print(f"Successfully loaded {rows_inserted} row(s) into "
              f"'{TABLE_NAME}' table in '{db_path}'.")
    finally:
        conn.close()

def main():
  import_csv("output\\baseline.csv")
  import_csv("output\\bad_robot.csv")
  import_csv("output\\broken_charger.csv")

if __name__ == "__main__":
    main()