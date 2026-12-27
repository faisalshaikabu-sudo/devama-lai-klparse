"""Task 4: Incremental Sync Service

Load one visible day of machine readings into a revision-aware SQLite database.
"""

import argparse
import csv
import sqlite3
from pathlib import Path

HOT_LIMIT_C = 30.0


def read_visible_rows(csv_path: Path, visible_day: int) -> list[dict[str, str]]:
    """Return rows from one machine file visible on the requested day."""
    with csv_path.open(newline="", encoding="utf-8-sig") as source:
        return [row for row in csv.DictReader(source)
                if int(row["visible_day"]) == visible_day]


def create_schema(connection: sqlite3.Connection) -> None:
    connection.execute("""
        CREATE TABLE IF NOT EXISTS readings (
            device_id TEXT NOT NULL,
            reading_id TEXT NOT NULL,
            revision INTEGER NOT NULL,
            ts TEXT NOT NULL,
            temp_c REAL NOT NULL,
            load_kg INTEGER NOT NULL,
            fan_on INTEGER NOT NULL,
            power TEXT NOT NULL,
            PRIMARY KEY (device_id, reading_id)
        )
    """)
    connection.commit()


def save_rows(connection: sqlite3.Connection, device_id: str,
              rows: list[dict[str, str]]) -> dict[str, int]:
    """Save rows, allowing only a strictly higher revision to replace data."""
    counts = {"new": 0, "corrected": 0, "unchanged": 0}
    for row in rows:
        existing = connection.execute(
            "SELECT revision FROM readings WHERE device_id=? AND reading_id=?",
            (device_id, row["reading_id"]),
        ).fetchone()
        if existing is None:
            connection.execute(
                "INSERT INTO readings VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (device_id, row["reading_id"], int(row["revision"]), row["ts"],
                 float(row["temp_c"]), int(row["load_kg"]), int(row["fan_on"]), row["power"]),
            )
            counts["new"] += 1
        elif int(row["revision"]) > existing[0]:
            connection.execute(
                "UPDATE readings SET revision=?, ts=?, temp_c=?, load_kg=?, fan_on=?, power=? "
                "WHERE device_id=? AND reading_id=?",
                (int(row["revision"]), row["ts"], float(row["temp_c"]), int(row["load_kg"]),
                 int(row["fan_on"]), row["power"], device_id, row["reading_id"]),
            )
            counts["corrected"] += 1
        else:
            counts["unchanged"] += 1
    connection.commit()
    return counts


def run(data_dir: Path, db_path: Path, visible_day: int) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as connection:
        create_schema(connection)
        for csv_path in sorted(data_dir.glob("*.csv")):
            device_id = csv_path.stem
            rows = read_visible_rows(csv_path, visible_day)
            counts = save_rows(connection, device_id, rows)
            print(f"{device_id}: new={counts['new']} corrected={counts['corrected']} "
                  f"unchanged={counts['unchanged']}")
            hot = [row for row in rows if float(row["temp_c"]) > HOT_LIMIT_C]
            for row in hot:
                print(f"  HOT {row['ts']} {float(row['temp_c']):.1f} C "
                      f"(reading {row['reading_id']})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Incrementally sync local machine readings")
    parser.add_argument("--day", type=int, choices=(1, 2, 3), default=1,
                        help="visible_day to import (default: 1)")
    parser.add_argument("--data-dir", type=Path,
                        default=Path(__file__).resolve().parent / "data")
    parser.add_argument("--db", type=Path,
                        default=Path(__file__).resolve().parent / "readings.sqlite3")
    args = parser.parse_args()
    run(args.data_dir, args.db, args.day)


if __name__ == "__main__":
    main()
