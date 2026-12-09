import pathlib
import sys

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from data import season_pairs


def row(player, season, iso, pa=500):
    return {"player_id": player, "season": season, "player_age": 25, "pa": pa,
            "isolated_power": iso, "avg_swing_speed": 72.0}


def test_pairs_consecutive_seasons_without_leaking_the_target():
    batters = pd.DataFrame([row(1, 2023, 0.100), row(1, 2024, 0.300), row(2, 2023, 0.200), row(2, 2025, 0.250)])
    pairs = season_pairs(batters)
    assert pairs[["player_id", "season"]].values.tolist() == [[1, 2023]]  # a gap year is not a pair
    assert pairs.next_iso.iloc[0] == 0.300
    assert abs(pairs.lg_iso.iloc[0] - 0.150) < 1e-9  # 2023 hitters only
