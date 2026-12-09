# Baseball research

Public player-evaluation research by Joshua Hagen.

## 1. Does bat speed improve next-season power projection?

**Question.** Given a hitter's season, does bat tracking tell us anything about next season's isolated
power (ISO) that past ISO and age do not?

**Answer.** Yes, modestly. Adding bat speed to a model that already knows past ISO and age lowered
held-out error from .0419 to .0396 RMSE, about 5% (95% bootstrap interval for the gain: .0008 to .0040).

**Results** (2025 features predicting 2026 ISO, 353 hitters, errors weighted by 2026 PA)

| Model | RMSE | MAE | 80% interval coverage |
|---|---|---|---|
| League average | .0501 | .0403 | |
| Last season ISO | .0503 | .0383 | |
| Shrunk ISO (300 PA) | .0419 | .0328 | |
| Bayesian: shrunk ISO + age | .0419 | .0321 | 84% |
| Bayesian: shrunk ISO + age + bat speed | .0396 | .0306 | 83% |

**What it means**
- Shrinkage does most of the work: raw last-season ISO is no better by RMSE than guessing league average.
- Without bat speed, the Bayesian model is no more accurate than simple shrinkage on RMSE.
- One standard deviation of bat speed is worth about .016 of next-season ISO, holding past ISO and age fixed.
- Intervals are slightly wide (83-84% coverage against a nominal 80%).

Full output: `results/model_output.txt`.

**Data.** Baseball Savant season leaderboards, 2023-2026. Bat tracking starts partway through 2023,
so that season's bat speed rests on a partial sample. Raw data is not committed.

**Method**
- SQL (SQLite) builds season-to-next-season pairs: `sql/season_pairs.sql`.
- Time-ordered test: train on 2023→2024 and 2024→2025, test once on 2025→2026.
- Baselines: league average, last year's ISO, and ISO shrunk toward league average by playing time.
- Bayesian hierarchical regression (PyMC) with a player effect and noise that shrinks as next-season
  plate appearances grow, fit with and without bat speed.
- Checks: RMSE, MAE, 80% interval coverage, sampler diagnostics.

**Known limits**
- Only hitters with 100+ PA in both seasons count, so players who lost their jobs are missing
  (survivorship bias).
- The test weights errors using next-season PA, which would not be known in advance.
- One test season. The bootstrap resamples hitters, so it does not measure season-to-season variation.

**Run**

    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    python src/fetch.py
    python src/model.py
    python -m pytest

## 2. Player evaluation

- [Carson Benge, after the 2026 season](reports/carson-benge-2026.md)

## How this was built

Written with help from an AI coding assistant (Claude Code).
