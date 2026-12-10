"""Load season files into SQLite and build the modeling table."""
import pathlib
import sqlite3

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]


def season_pairs(batters: pd.DataFrame) -> pd.DataFrame:
    with sqlite3.connect(":memory:") as db:
        batters.to_sql("batters", db, index=False)
        return pd.read_sql((ROOT / "sql" / "season_pairs.sql").read_text(), db)


def batters() -> pd.DataFrame:
    files = sorted((ROOT / "data").glob("batters_*.csv"))
    if not files:
        raise SystemExit("No data. See 'Run it' in the README.")
    frames = [pd.read_csv(f, encoding="utf-8-sig") for f in files]
    return pd.concat(frames, ignore_index=True).rename(columns={"year": "season"})


def load() -> pd.DataFrame:
    return season_pairs(batters())


def current_season(season: int) -> pd.DataFrame:
    """Features for one season's hitters, named the same way as in the season pairs."""
    now = batters().query("season == @season").dropna(subset=["avg_swing_speed"])
    lg_iso = (now.isolated_power * now.pa).sum() / now.pa.sum()
    renamed = {"last_name, first_name": "name", "player_age": "age", "isolated_power": "iso", "avg_swing_speed": "bat_speed"}
    return now.rename(columns=renamed).assign(lg_iso=lg_iso).reset_index(drop=True)
