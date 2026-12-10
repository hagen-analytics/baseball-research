# Does bat speed improve power projection?

[![tests](https://github.com/hagen-analytics/baseball-research/actions/workflows/tests.yml/badge.svg)](https://github.com/hagen-analytics/baseball-research/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![Data](https://img.shields.io/badge/data-Statcast%202023--2026-lightgrey)

**Yes, modestly.** Adding Statcast bat speed to a model that already knows a hitter's past power and
age cut error on next-season isolated power (ISO) by about 5% in a held-out season.

By Joshua Hagen · [Player evaluation: Carson Benge](reports/carson-benge-2026.md)

## Why it matters

Past power is noisy. If a physical measurement adds information the stat line does not, it can change
which hitters a club expects to gain or lose power.

## Results

Trained on 2023→2024 and 2024→2025. Tested once on 2025→2026 (353 hitters, errors weighted by 2026 PA).

![Projection error by model](results/figures/model_error.png)

| Model | RMSE | MAE | 80% interval coverage |
|---|---|---|---|
| League average | .0501 | .0403 | |
| Last season's ISO | .0503 | .0383 | |
| Shrunk ISO (300 PA) | .0419 | .0328 | |
| Bayesian: shrunk ISO + age | .0419 | .0321 | 84% |
| **Bayesian: shrunk ISO + age + bat speed** | **.0396** | **.0306** | **83%** |

The gain from bat speed is .0023 RMSE (95% bootstrap interval .0008 to .0040).

![Projection miss by bat speed](results/figures/bat_speed_signal.png)

**Takeaways**
- Shrinkage does most of the work. Raw last-season ISO is no better by RMSE than guessing league average.
- Without bat speed, the Bayesian model does not beat simple shrinkage on RMSE.
- Slower swingers tended to fall short of their shrunk-ISO projection. The fastest fifth did not
  beat it by more than the group just below.

## 2027 projections

The model refit on all three season pairs, assuming 500 PA. Shown: the hitters (300+ PA in 2026)
whose projection moves most when bat speed is added.

**Bat speed raises the projection**

| Hitter | 2027 ISO (80% interval) | Without bat speed |
|---|---|---|
| Vladimir Guerrero Jr. | .149 (.097–.200) | .110 |
| Garrett Mitchell | .185 (.134–.236) | .148 |
| Jordan Walker | .213 (.162–.265) | .179 |
| Henry Bolte | .171 (.119–.223) | .137 |
| Jo Adell | .186 (.135–.237) | .152 |

**Bat speed lowers the projection**

| Hitter | 2027 ISO (80% interval) | Without bat speed |
|---|---|---|
| Luis Arraez | .080 (.028–.130) | .115 |
| Jacob Wilson | .101 (.049–.152) | .134 |
| Steven Kwan | .057 (.006–.108) | .089 |
| Isaac Paredes | .140 (.088–.192) | .169 |
| Chase Meidroth | .118 (.065–.171) | .141 |

The intervals are wide: these are shifts in expectation, not confident calls. Hitters who create power
by pulling fly balls (Paredes is the usual example) are a likely blind spot, because the model does not
see batted-ball direction.

## Method

- **Data:** Baseball Savant batter leaderboards, 2023–2026, hitters with 100+ PA. No data files are
  included in this repository.
- **Features:** built in SQL ([`sql/season_pairs.sql`](sql/season_pairs.sql)) from season *t* only, to
  predict season *t+1*.
- **Baselines:** league average, last season's ISO, and ISO shrunk toward league average by playing time.
- **Model:** Bayesian hierarchical regression in PyMC with a player effect, and noise that falls as
  next-season PA rise. Fit with and without bat speed.
- **Validation:** time-ordered split; shrinkage strength and feature scaling set on training seasons
  only; interval coverage and sampler diagnostics checked ([full output](results/model_output.txt)).

## Limitations

- Hitters must reach 100 PA in both seasons, so those who lost their jobs are missing (survivorship bias).
- Test errors are weighted by next-season PA, which is not known in advance.
- One test season. The bootstrap resamples hitters, not seasons.
- Bat tracking starts partway through 2023.
- No park, batted-ball direction, swing length or injury information.

## Next steps

- Add swing length, attack angle and pulled fly-ball rate.
- Backtest again after 2027.
- Model playing time, to address survivorship.

## Run it

First download the data yourself: on Baseball Savant's custom batter leaderboard, choose a season,
a 100 PA minimum and the columns age, PA, ISO and bat speed, then use its CSV download. Save each
season from 2023 to 2026 as `data/batters_<year>.csv`. Use of that data is subject to
[MLB's terms](https://www.mlb.com/official-information/terms-of-use).

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python src/model.py     # fit, evaluate and project (about 10 minutes)
python src/figures.py   # draw charts
python -m pytest
```

## Project structure

```
sql/       season-pair query
src/       data, model, figures
tests/     leakage check on the season pairs
results/   scores, model output, figures
reports/   player evaluations
```

## Credits

Data from [Baseball Savant](https://baseballsavant.mlb.com), © MLB Advanced Media. This is an
independent, non-commercial project, not affiliated with or endorsed by MLB or any club. Built with help from an AI coding
assistant (Claude Code).
