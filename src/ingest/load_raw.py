"""
Load the extracted Nav CSVs into the `raw` schema of a DuckDB database.

Responsibilities:
  Python (here): resolve the Excel layout (title rows, header blocks,
                 empty columns, section assignment).
  dbt:           cast types, filter total rows, unpivot months,
                 map counties, test.

All source values stay VARCHAR: "*" (suppressed) and "03" (leading zero)
must survive unchanged.

Usage: python src/ingest/load_raw.py
"""

import csv
import re
from datetime import datetime, timezone
from pathlib import Path

import duckdb

# Project root, two levels above src/ingest/. Independent of the working dir.
ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "warehouse.duckdb"
RAW_DIR = ROOT / "data" / "raw"

MONTHS = ["Januar", "Februar", "Mars", "April", "Mai", "Juni", "Juli",
          "August", "September", "Oktober", "November", "Desember"]
# Always 12 columns, so the schema stays stable across monthly releases.
MONTH_COLUMNS = [m.lower() for m in MONTHS]


def read_rows(path):
    """Read a comma-separated UTF-8 CSV into a list of stripped rows."""
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [[cell.strip() for cell in row] for row in csv.reader(f)]


def month_positions(header, path):
    """Map month name -> column index, based on a header row.

    Resolving by name skips the empty columns in the Excel layout.
    """
    found = [cell for cell in header if cell in MONTHS]
    # A release covers January up to the reporting month, without gaps.
    if found != MONTHS[:len(found)]:
        raise ValueError(f"Unexpected months in {path.name}: {found}")
    return {month: header.index(month) for month in found}


def month_values(row, positions):
    """Return 12 values; months not yet published are None."""
    return [row[positions[m]] if m in positions else None for m in MONTHS]


def row_type(label):
    """Flag totals instead of dropping them; dbt uses them in tests."""
    return "total" if label.startswith("I alt") else "detail"


def check_year(rows, path):
    """Guard against loading a file from another year into this folder."""
    for row in rows[:10]:
        for cell in row:
            match = re.fullmatch(r"Januar - \w+ (\d{4})", cell)
            if match and match.group(1) == path.parent.name:
                return
    raise ValueError(f"{path.name}: no title for year {path.parent.name}")


def parse_blocks(path):
    """Parse a sheet made of stacked tables (unemployment and occupation).

    Layout per block (column 0 is always empty):
        ,Rogaland,,,                 <- section (only the label set)
        ,,Januar,Februar,...         <- header
        ,I alt Rogaland,5815,...     <- section total
        ,1101 Eigersund,197,...      <- detail row

    The last seen section is carried forward onto every data row.
    """
    rows = read_rows(path)
    check_year(rows, path)
    section = None
    positions = None
    result = []

    for n, row in enumerate(rows, start=1):
        if "Januar" in row:
            positions = month_positions(row, path)
            continue

        label = row[1] if len(row) > 1 else ""
        if not label:
            continue  # blank line or sheet heading
        if not any(row[2:]):
            # Section name. Title lines also match and get overwritten.
            section, positions = label, None
            continue
        if positions is None:
            if section is None:
                continue  # sheet heading above the first section
            raise ValueError(f"{path.name}, line {n}: data without header")

        result.append([section, label, row_type(label),
                       *month_values(row, positions),
                       path.parent.name, path.name, n])
    return result


def parse_ledige(path):
    """Unemployment by municipality; the section is the county name."""
    columns = ["fylke_navn", "kommune", "row_type", *MONTH_COLUMNS, "aar"]
    return columns, parse_blocks(path)


def parse_stillinger_yrke(path):
    """Vacancies by occupation; the section is the branch."""
    columns = ["branche", "yrke", "row_type", *MONTH_COLUMNS, "aar"]
    return columns, parse_blocks(path)


def parse_stillinger_kommune(path):
    """Vacancies by municipality: one flat table below the title rows.

    Columns: empty, county number, "<nr> <name>", months.
    """
    rows = read_rows(path)
    check_year(rows, path)
    positions = None
    result = []

    for n, row in enumerate(rows, start=1):
        if "Januar" in row:
            positions = month_positions(row, path)
            continue
        if positions is None or not any(row):
            continue  # title rows and blank lines

        fylke_nr, label = row[1], row[2]
        result.append([fylke_nr, label, row_type(label),
                       *month_values(row, positions),
                       path.parent.name, path.name, n])

    columns = ["fylke_nr", "kommune", "row_type", *MONTH_COLUMNS, "aar"]
    return columns, result


def write_table(con, table, columns, rows):
    """Recreate raw.<table>. Full refresh, so reruns are idempotent."""
    if not rows:
        raise ValueError(f"No rows parsed for raw.{table}")

    # source_file, source_row and loaded_at provide lineage.
    all_columns = [*columns, "source_file", "source_row"]
    definition = ", ".join(
        f"{c} {'INTEGER' if c == 'source_row' else 'VARCHAR'}"
        for c in all_columns
    )
    con.execute(f"CREATE OR REPLACE TABLE raw.{table} "
                f"({definition}, loaded_at TIMESTAMPTZ)")

    loaded_at = datetime.now(timezone.utc)
    placeholders = ", ".join("?" * (len(all_columns) + 1))
    con.executemany(
        f"INSERT INTO raw.{table} VALUES ({placeholders})",
        # Empty cells become NULL, not 0: Nav may mean "none" or "not reported".
        [[None if v == "" else v for v in row] + [loaded_at] for row in rows],
    )
    print(f"raw.{table}: {len(rows)} rows loaded")


def parse_all_years(parser, source, filename):
    """Run a parser on every data/raw/<source>/<year>/ folder and combine."""
    paths = sorted((RAW_DIR / source).glob(f"[0-9][0-9][0-9][0-9]/{filename}"))
    if not paths:
        raise FileNotFoundError(f"No {filename} below {RAW_DIR / source}")
    rows = []
    for path in paths:
        columns, year_rows = parser(path)
        rows.extend(year_rows)
    return columns, rows


def main():
    # Parse everything before writing, so a bad file leaves the DB untouched.
    tables = {
        "ledige_kommune": parse_all_years(
            parse_ledige, "nav_ledige", "fylke_kommune.csv"),
        "stillinger_kommune": parse_all_years(
            parse_stillinger_kommune, "nav_stillinger", "kommune.csv"),
        "stillinger_yrke": parse_all_years(
            parse_stillinger_yrke, "nav_stillinger", "yrke.csv"),
    }

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(DB_PATH)) as con:
        # All three tables or none.
        con.execute("BEGIN")
        con.execute("CREATE SCHEMA IF NOT EXISTS raw")
        for table, (columns, rows) in tables.items():
            write_table(con, table, columns, rows)
        con.execute("COMMIT")


if __name__ == "__main__":
    main()