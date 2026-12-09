"""Download Baseball Savant batter leaderboards, one CSV per season, into data/."""
import io
import pathlib
import urllib.request

import pandas as pd

DATA = pathlib.Path(__file__).resolve().parents[1] / "data"
SEASONS = range(2023, 2027)
COLUMNS = ["player_id", "player_age", "pa", "isolated_power", "avg_swing_speed"]
URL = (
    "https://baseballsavant.mlb.com/leaderboard/custom?year={year}&type=batter&min=100"
    "&selections=player_age,pa,isolated_power,avg_swing_speed&csv=true"
)


def main():
    DATA.mkdir(exist_ok=True)
    for year in SEASONS:
        request = urllib.request.Request(URL.format(year=year), headers={"User-Agent": "research-script"})
        with urllib.request.urlopen(request, timeout=60) as response:
            frame = pd.read_csv(io.BytesIO(response.read()), encoding="utf-8-sig")
        missing = set(COLUMNS) - set(frame.columns)
        if missing or frame.empty:
            raise SystemExit(f"{year}: unexpected file. Missing {missing}; got {list(frame.columns)}")
        frame[COLUMNS].assign(season=year).to_csv(DATA / f"batters_{year}.csv", index=False)
        print(year, len(frame), "hitters")


if __name__ == "__main__":
    main()
