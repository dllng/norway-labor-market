"""Run the whole pipeline: Excel -> CSV -> DuckDB -> dbt build (incl. tests)."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

STEPS = [
    (ROOT, [sys.executable, "src/ingest/extract_excel.py"]),
    (ROOT, [sys.executable, "src/ingest/load_raw.py"]),
    (ROOT / "dbt", [sys.executable, "-m", "dbt.cli.main", "build",
                    "--profiles-dir", "."]),
]


def main():
    for cwd, command in STEPS:
        # check=True stops the pipeline on the first failing step.
        subprocess.run(command, cwd=cwd, check=True)


if __name__ == "__main__":
    main()
