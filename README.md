# Task 2: Data File Parser Package and CLI

## What one line looks like

Example from `C01_2026-11-14_E.kl3`, line 9:

```text
R|0001|G0026|16:04|10.26|76.4|3.0|C|0B
```

Splitting this line at `|` gives nine parts: record tag (`R`), bag token (`0001`), grower code (`G0026`), time (`16:04`), weight (`10.26`), fine leaf count (`76.4`), moisture (`3.0`), leaf type (`C`), and checksum (`0B`).

## How to run

1. Keep `parser.py` and the `exports` folder together.
2. Open a terminal in this folder.
3. Run `python parser.py`.

The program loops through all `.kl3` files in `exports`. It skips blank lines, headers, and non-record lines. For each `R` record it checks three rules in order: exactly nine fields, a matching checksum, and a numeric weight in field five. It writes accepted records to `good_lines.csv` and rejected records to `broken_lines.csv`, including the file name, line number, original line, and reason. In this dataset it read 32 files and found 15 broken lines; 1784 lines passed the three selected checks.

## Results

- Files read: **32**
- Lines passing the selected checks: **1784**
- Broken lines: **15**
- Wrong field count: **2**
- Checksum failures: **12**
- Invalid weight values: **1**

The full row-level results are in `good_lines.csv` and `broken_lines.csv`.

## Example broken lines

- `C02_2026-11-14_E.kl3`, line 32: checksum does not match.
- `C02_2026-11-14_M.kl3`, line 41: checksum does not match.
- `C02_2026-11-15_E.kl3`, line 30: checksum does not match.
- `C02_2026-11-15_M.kl3`, line 43: checksum does not match.
- `C02_2026-11-15_M.kl3`, line 50: checksum does not match.
- `C04_2026-11-14_M.kl3`, line 8: checksum does not match.
- `C04_2026-11-15_E.kl3`, line 29: checksum does not match.
- `C05_2026-11-14_M.kl3`, line 26: checksum does not match.
- `C05_2026-11-14_M.kl3`, line 51: checksum does not match.
- `C06_2026-11-14_E.kl3`, line 46: wrong number of fields (expected 9).
- `C06_2026-11-14_M.kl3`, line 21: checksum does not match.
- `C07_2026-11-14_M.kl3`, line 54: weight is not a valid number.
- `C07_2026-11-15_E.kl3`, line 57: wrong number of fields (expected 9).
- `C07_2026-11-15_M.kl3`, line 10: checksum does not match.
- `C08_2026-11-14_M.kl3`, line 35: checksum does not match.
