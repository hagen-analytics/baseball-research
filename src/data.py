"""Load season files into SQLite and build the modeling table."""
import pathlib
import sqlite3

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]


def season_pairs(batters: pd.DataFrame) -> pd.DataFrame:
    with sqlite3.connect(":memory:") as db:
        batters.to_sql("batters", db, index=False)
        return pd.read_sql((ROOT / "sql" / "season_pairs.sql").read_text(), db)


def load() -> pd.DataFrame:
    files = sorted((ROOT / "data").glob("batters_*.csv"))
    if not files:
        raise SystemExit("No data. Run: python src/fetch.py")
    return season_pairs(pd.concat([pd.read_csv(f) for f in files], ignore_index=True))
