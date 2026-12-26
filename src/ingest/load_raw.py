"""
Lädt die drei Nav-CSV-Dateien in das Schema `raw` einer DuckDB-Datei.

Arbeitsteilung:
  Python (hier): Dateien lesen und die Excel-Struktur auflösen
                 (Überschriftenblöcke, leere Spalte, Branchenzugehörigkeit).
  dbt (später):  Zahlen umwandeln, Summenzeilen filtern, Monate in Zeilen
                 drehen, Fylke zuordnen, testen.

Alle Werte bleiben TEXT: "1.349" (Tausenderpunkt), "2,6" (Dezimalkomma),
"*" (unterdrückt) und "0301" (führende Null) werden nicht verändert.

Aufruf:  python src/ingest/load_raw.py
"""

import csv
from datetime import datetime, timezone
from pathlib import Path

import duckdb

# Projekt-Hauptordner: zwei Ebenen über src/ingest/. So funktioniert das
# Skript unabhängig davon, aus welchem Ordner du es startest.
ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "warehouse.duckdb"

LEDIGE_FILE = ROOT / "data/raw/nav_ledige/2026/fylke_kommune_desember.csv"
KOMMUNE_FILE = ROOT / "data/raw/nav_stillinger/2026/kommune.csv"
YRKE_FILE = ROOT / "data/raw/nav_stillinger/2026/yrke.csv"

# ACHTUNG: Die Arbeitslosen-Datei enthält KEINE Monatsangabe.
# Prüfe in der Nav-Quelle, für welchen Monat sie gilt, und passe den Wert an.
LEDIGE_PERIODE = "2026-11"

YEAR = "2026"
MONTHS = ["Januar", "Februar", "Mars", "April", "Mai", "Juni", "Juli",
          "August", "September", "Oktober", "November"]
MONTH_COLUMNS = [m.lower() for m in MONTHS]  # Spaltennamen in DuckDB


def read_rows(path, encoding):
    """Liest eine CSV mit Semikolon und gibt eine Liste von Zeilen zurück.

    Die Dateien haben unterschiedliche Kodierungen:
      - Arbeitslose: cp1252 (normaler CSV-Export aus Excel unter Windows)
      - Stellen:     utf-8-sig (UTF-8 mit BOM; "-sig" entfernt das BOM)
    """
    with path.open(encoding=encoding, newline="") as f:
        return list(csv.reader(f, delimiter=";"))


def parse_ledige(path):
    """Arbeitslose: eine saubere Tabelle mit genau einer Kopfzeile.

    Die Datei mischt Ebenen (Land, Fylke, Kommune) und enthält doppelte
    Zeilen (z. B. "Ukjent"). Alles bleibt in raw; dbt filtert später.
    """
    rows = read_rows(path, "cp1252")
    expected = ["Fylkenr", "Fylkenavn", "Kommunenr", "Kommunenavn",
                "Antall helt ledige",
                "Helt ledige i prosent av arbeidsstyrken"]
    # Lieber abbrechen als falsche Spalten laden.
    if rows[0] != expected:
        raise ValueError(f"Unerwartete Spalten in {path.name}: {rows[0]}")

    result = []
    # enumerate(..., start=2): Zeilennummer in der Originaldatei merken.
    for line_no, row in enumerate(rows[1:], start=2):
        if len(row) != len(expected):
            raise ValueError(f"{path.name}, Zeile {line_no}: {row}")
        result.append([*row, LEDIGE_PERIODE, path.name, line_no])

    columns = ["fylke_nr", "fylke_navn", "kommune_nr", "kommune_navn",
               "helt_ledige", "ledige_prosent", "periode"]
    return columns, result


def month_positions(header, path):
    """Findet die Spaltenposition jedes Monats anhand der Kopfzeile.

    Dadurch stört die leere Spalte zwischen Januar und Februar nicht.
    """
    found = [name.strip() for name in header[1:] if name.strip()]
    if found != MONTHS:
        raise ValueError(f"Unerwartete Monate in {path.name}: {found}")
    return [header.index(month) for month in MONTHS]


def parse_stillinger_kommune(path):
    """Stellen je Kommune. Die erste Spalte ist z. B. "0301 Oslo - Oslove"."""
    rows = read_rows(path, "utf-8-sig")
    header = rows[0]
    positions = month_positions(header, path)

    # Spalten ohne Überschrift dürfen wir nur weglassen, wenn sie leer sind.
    unused = [i for i in range(1, len(header)) if i not in positions]
    if any(row[i].strip() for row in rows[1:] for i in unused):
        raise ValueError(f"{path.name}: Spalte ohne Überschrift enthält Daten")

    # Die Zeile "I alt" (Gesamtsumme) bleibt drin, als Kontrollwert für dbt.
    result = [
        [row[0].strip(), *[row[i] for i in positions], YEAR, path.name, n]
        for n, row in enumerate(rows[1:], start=2)
        if row and row[0].strip()
    ]
    return ["kommune", *MONTH_COLUMNS, "aar"], result


def parse_stillinger_yrke(path):
    """Stellen je Beruf: viele kleine Tabellen untereinander.

    Aufbau je Block:
        Ledere;;;;                  <- Branche (nur erste Zelle gefüllt)
        ;Januar;Februar;...         <- Kopfzeile (erste Zelle leer)
        I alt ledere;1.666;...      <- Summe der Branche
        Politikere og toppledere;.. <- einzelne Berufsgruppe
        ;;;;                        <- Leerzeile (manchmal fehlt sie)

    Wir merken uns die zuletzt gelesene Branche und schreiben sie in jede
    folgende Datenzeile. So bleibt die Zuordnung erhalten.
    """
    rows = read_rows(path, "utf-8-sig")
    branche = None
    positions = None
    result = []

    for n, row in enumerate(rows, start=1):
        first = row[0].strip() if row else ""
        others = [cell.strip() for cell in row[1:]]

        if not first and not any(others):
            continue  # Leerzeile
        if not first:
            positions = month_positions(row, path)  # Kopfzeile eines Blocks
            continue
        if not any(others):
            # Titel ("Januar - november 2026") oder Name einer Branche.
            # Der Titel wird direkt danach von "Ledere" überschrieben.
            branche, positions = first, None
            continue
        if branche is None or positions is None:
            raise ValueError(f"{path.name}, Zeile {n}: Daten ohne Kopfzeile")

        # "I alt ..." ist die Branchensumme. Wir laden sie mit und
        # kennzeichnen sie, statt sie hier zu löschen.
        row_type = "total" if first.startswith("I alt ") else "detail"
        result.append([branche, first, row_type,
                       *[row[i] for i in positions], YEAR, path.name, n])

    return ["branche", "yrke", "row_type", *MONTH_COLUMNS, "aar"], result


def write_table(con, table, columns, rows):
    """Legt raw.<table> neu an (idempotent: kein Anhängen, keine Duplikate)."""
    # Diese drei Spalten dokumentieren die Herkunft jeder Zeile.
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
        # Leere Zellen werden NULL, NICHT 0: Wir wissen nicht, ob Nav damit
        # "null Stellen" oder "keine Angabe" meint.
        [[None if v == "" else v for v in row] + [loaded_at] for row in rows],
    )
    print(f"raw.{table}: {len(rows)} Zeilen geladen")


def main():
    # Erst alle Dateien lesen und prüfen, dann schreiben. Ist eine Datei
    # fehlerhaft, bleibt die Datenbank unverändert.
    tables = {
        "ledige_kommune": parse_ledige(LEDIGE_FILE),
        "stillinger_kommune": parse_stillinger_kommune(KOMMUNE_FILE),
        "stillinger_yrke": parse_stillinger_yrke(YRKE_FILE),
    }

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(DB_PATH)) as con:
        # Transaktion: entweder alle drei Tabellen oder keine.
        con.execute("BEGIN")
        con.execute("CREATE SCHEMA IF NOT EXISTS raw")
        for table, (columns, rows) in tables.items():
            write_table(con, table, columns, rows)
        con.execute("COMMIT")


if __name__ == "__main__":
    main()