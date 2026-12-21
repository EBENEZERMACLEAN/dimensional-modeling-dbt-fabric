"""Load the raw CSV files into the bronze schema of the local DuckDB database.

Local only (module M3): Fabric uses its own ingestion (module M5).
Bronze = data as received: every column is loaded as text, nothing is cleaned here (dbt does it).
Usage: python scripts/load_bronze.py --raw data/raw --db data/warehouse.duckdb
"""

import argparse
import re
from pathlib import Path

import duckdb


def load(raw, db):
    files = sorted(Path(raw).glob("*/*.csv"))
    if not files:
        raise SystemExit(f"No CSV file in {raw}: run scripts/generate_data.py first.")
    Path(db).parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(db)
    con.execute("CREATE SCHEMA IF NOT EXISTS bronze")
    for path in files:
        table = path.stem
        # The file name becomes a table name: accept only lower-case letters and "_"
        if not re.fullmatch(r"[a-z_]+", table):
            raise SystemExit(f"Unexpected file name: {path.name}")
        con.execute(
            f"CREATE OR REPLACE TABLE bronze.{table} AS "
            "SELECT * FROM read_csv(?, header = true, all_varchar = true)",
            [path.as_posix()],
        )
        count = con.execute(f"SELECT count(*) FROM bronze.{table}").fetchone()[0]
        print(f"bronze.{table} : {count} rows")
    con.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Load data/raw/*/*.csv into the bronze schema (DuckDB)."
    )
    parser.add_argument("--raw", default="data/raw")
    parser.add_argument("--db", default="data/warehouse.duckdb")
    args = parser.parse_args()
    load(args.raw, args.db)
