"""
Extract one sheet from each Nav Excel file into a comma-separated CSV.

The export is 1:1: layout, header blocks, empty columns and "*" (suppressed)
are preserved. Parsing and cleaning happen downstream.

Input:  data/excel/*.xlsx
Output: data/raw/<source>/<year>/<name>.csv  (UTF-8, comma-separated)

Usage:  python src/ingest/extract_excel.py
"""

import csv
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2]
INPUT_DIR = ROOT / "data" / "excel"
RAW_DIR = ROOT / "data" / "raw"

# (file name pattern, sheet name, output path below data/raw)
# Nav prefixes files with YYYYMM; downloads may use "_" or " " in the name,
# so only the table ID is matched.
EXPORTS = [
    ("*HL060*.xlsx", "3. Kommune Antall", "nav_ledige/{year}/fylke_kommune.csv"),
    ("*STIL030*.xlsx", "4. Antall. Kommune", "nav_stillinger/{year}/kommune.csv"),
    ("*STIL040*.xlsx", "1. Antall", "nav_stillinger/{year}/yrke.csv"),
]


def find_latest_per_year(pattern):
    """Return {year: newest matching file} (names start with YYYYMM)."""
    matches = sorted(INPUT_DIR.glob(pattern))
    if not matches:
        raise FileNotFoundError(f"No file matching {pattern} in {INPUT_DIR}")
    latest = {}
    for path in matches:  # sorted, so later releases overwrite earlier ones
        if not path.name[:4].isdigit():
            raise ValueError(f"{path.name}: expected a YYYYMM prefix")
        latest[path.name[:4]] = path
    return latest


def export_sheet(source, sheet_name, target):
    """Write all rows of one sheet to a CSV file."""
    # data_only=True returns cell values instead of formulas.
    workbook = load_workbook(source, data_only=True)
    if sheet_name not in workbook.sheetnames:
        raise ValueError(f"{source.name}: sheet '{sheet_name}' not found. "
                         f"Available: {workbook.sheetnames}")

    rows = list(workbook[sheet_name].iter_rows(values_only=True))
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="") as f:
        # csv.writer quotes values containing commas and writes None as "".
        csv.writer(f, delimiter=",").writerows(rows)
    print(f"{source.name} [{sheet_name}] -> {target.relative_to(ROOT)} "
          f"({len(rows)} rows)")


def main():
    for pattern, sheet_name, output in EXPORTS:
        for year, source in find_latest_per_year(pattern).items():
            export_sheet(source, sheet_name, RAW_DIR / output.format(year=year))


if __name__ == "__main__":
    main()