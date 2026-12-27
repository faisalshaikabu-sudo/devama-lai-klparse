"""
Task 2: Data File Parser Package and CLI

Run from this folder:
    python parser.py
The script reads every .kl3 file in ./exports and writes:
    good_lines.csv
    broken_lines.csv
"""
import csv
import re
from pathlib import Path

EXPORTS_DIR = Path(__file__).parent / "exports"
GOOD_CSV = Path(__file__).parent / "good_lines.csv"
BROKEN_CSV = Path(__file__).parent / "broken_lines.csv"

NUMBER_PATTERN = re.compile(r"\d+(?:[.,]\d+)?")

def calculate_checksum(body):
    """XOR the ASCII byte values in the record body."""
    result = 0
    for byte in body.encode("ascii"):
        result ^= byte
    return f"{result:02X}"

def validate_line(line):
    """Return (is_good, reason, fields) using three selected format rules."""
    fields = line.split("|")

    # Rule 1: an R record must contain exactly nine fields.
    if len(fields) != 9:
        return False, "wrong number of fields (expected 9)", fields

    # Rule 2: the final field must match the XOR checksum of the record body.
    expected = calculate_checksum("|".join(fields[:-1]))
    if fields[-1].upper() != expected:
        return False, "checksum does not match", fields

    # Rule 3: the quantity/weight field must be a valid decimal number.
    if not NUMBER_PATTERN.fullmatch(fields[4]):
        return False, "weight is not a valid number", fields

    return True, "", fields

def main():
    if not EXPORTS_DIR.is_dir():
        print("Error: exports folder was not found.")
        return 1

    good_rows = []
    broken_rows = []
    files = sorted(EXPORTS_DIR.glob("*.kl3"))

    for file_path in files:
        # utf-8-sig accepts a possible byte order mark at the start.
        with file_path.open("r", encoding="utf-8-sig", errors="replace") as file:
            for line_no, raw_line in enumerate(file, start=1):
                line = raw_line.strip()
                if not line or line.startswith("#") or not line.startswith("R|"):
                    continue

                is_good, reason, _parts = validate_line(line)
                row = [file_path.name, line_no, line]
                if is_good:
                    good_rows.append(row)
                else:
                    broken_rows.append(row + [reason])
                    print(f"{file_path.name}:{line_no}: {reason}: {line}")

    with GOOD_CSV.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["file_name", "line_no", "raw_line"])
        writer.writerows(good_rows)

    with BROKEN_CSV.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["file_name", "line_no", "raw_line", "reason"])
        writer.writerows(broken_rows)

    print(f"Files read: {len(files)}")
    print(f"Good lines: {len(good_rows)}")
    print(f"Broken lines: {len(broken_rows)}")
    print(f"Saved: {GOOD_CSV.name}, {BROKEN_CSV.name}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
