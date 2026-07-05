"""Run the SQL pipeline against the DuckDB warehouse, in order.
Usage:  python src/run_pipeline.py   (run from repo root)
"""
import sys
import time
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "warehouse.duckdb"
SQL_DIR = ROOT / "sql"
PRICES = ROOT / "data" / "raw" / "prices.csv"


def main() -> None:
    if not PRICES.exists():
        sys.exit(f"No prices file: {PRICES}\nRun: python src/make_sample.py")
    (ROOT / "data" / "processed").mkdir(parents=True, exist_ok=True)

    con = duckdb.connect(str(DB))
    con.execute(f"SET file_search_path='{ROOT.as_posix()}'")
    for script in sorted(SQL_DIR.glob("*.sql")):
        t0 = time.time()
        print(f"-> {script.name} ...", flush=True)
        result = con.execute(script.read_text(encoding="utf-8"))
        try:
            df = result.fetchdf()
            if not df.empty:
                print(df.to_string(index=False))
        except Exception:
            pass
        print(f"   done in {time.time() - t0:.2f}s")
    con.close()
    print(f"\nWarehouse built: {DB}\nPower BI exports in data/processed/")


if __name__ == "__main__":
    main()
