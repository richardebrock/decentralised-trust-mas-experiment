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

CONTAINMENT_TABLE_NAME = "containment"
SIMRUN_TABLE_NAME = "simrun"

CONTAINMENT_COLUMNS = [
    ("seed", "INTEGER"),
    ("consensus", "INTEGER"),
    ("max_strikes", "INTEGER"),
    ("first_step", "INTEGER"),
    ("last_step", "INTEGER"),
]

SIMRUN_COLUMNS = [
    ("steps", "INTEGER"),
    ("seed", "INTEGER"),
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

def create_table(conn, table_name, columns):
    """Create the containment table if it doesn't already exist."""
    columns_sql = ",\n    ".join(f"{name} {sqltype}" for name, sqltype in columns)
    create_sql = f"""
    CREATE TABLE IF NOT EXISTS {table_name} (
        {columns_sql}
    );
    """
    conn.execute(create_sql)
    conn.commit()


def load_csv(conn, csv_path, table_name, column_names):
    """Read the CSV file and insert each row into the containment table."""
    placeholders = ", ".join("?" for _ in column_names)
    insert_sql = f"INSERT INTO {table_name} ({', '.join(column_names)}) VALUES ({placeholders})"

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows_inserted = 0
        for row in reader:
            values = [row[col] for col in column_names]
            conn.execute(insert_sql, values)
            rows_inserted += 1

    conn.commit()
    return rows_inserted


def import_csv(csv_path, table_name, columns):    
    csv_dir = os.path.dirname(csv_path)
    csv_basename = os.path.splitext(os.path.basename(csv_path))[0]
    db_path = os.path.join(csv_dir, csv_basename + ".sqlite")
    conn = sqlite3.connect(db_path)
    try:
        create_table(conn, table_name, columns)
        rows_inserted = load_csv(conn, csv_path, table_name, [col[0] for col in columns])
        print(f"Successfully loaded {rows_inserted} row(s) into "
              f"'{table_name}' table in '{db_path}'.")
    finally:
        conn.close()

def main():
  import_csv("..\\..\\output\\containment_history.csv", CONTAINMENT_TABLE_NAME, CONTAINMENT_COLUMNS)
  import_csv("..\\..\\output\\baseline.csv", SIMRUN_TABLE_NAME, SIMRUN_COLUMNS)
  import_csv("..\\..\\output\\bad_robot.csv", SIMRUN_TABLE_NAME, SIMRUN_COLUMNS)
  import_csv("..\\..\\output\\broken_charger.csv", SIMRUN_TABLE_NAME, SIMRUN_COLUMNS)

if __name__ == "__main__":
    main()