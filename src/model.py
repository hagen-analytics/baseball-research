"""Compare ISO projections on a held-out final season."""
import arviz as az
import numpy as np
import pandas as pd
import pymc as pm

from data import ROOT, current_season, load

TEST_SEASON = 2025  # features from 2025, target is 2026
SHRINK_PA = [50, 100, 200, 300, 500, 800]


def shrunk_iso(frame, k):
    """Pull ISO toward that season's league mean; fewer PA means a stronger pull."""
    return (frame.iso * frame.pa + frame.lg_iso * k) / (frame.pa + k)


def score(name, truth, prediction, weight):
    error = prediction - truth
    return {
        "model": name,
        "rmse": np.sqrt(np.average(error**2, weights=weight)),
        "mae": np.average(np.abs(error), weights=weight),
    }


def rmse_gain(truth, base, new, weight, samples=5000):
    """Bootstrap over hitters: how much lower is the RMSE of `new` than `base`?"""
    rng = np.random.default_rng(7)
    gains = []
    for _ in range(samples):
        i = rng.integers(0, len(truth), len(truth))
        gains.append(score("", truth[i], base[i], weight[i])["rmse"] - score("", truth[i], new[i], weight[i])["rmse"])
    return np.quantile(gains, [0.025, 0.5, 0.975])


def bayes(train, test, features, k):
    """Predict next ISO minus the current league mean. Returns posterior predictive draws."""
    def design(frame):
        extra = {"shrunk": shrunk_iso(frame, k) - frame.lg_iso, "age": frame.age, "bat_speed": frame.bat_speed}
        return pd.DataFrame(extra)[features]

    x_train, x_test = design(train), design(test)
    mean, sd = x_train.mean(), x_train.std()  # fit on training seasons only
    x_train = ((x_train - mean) / sd).to_numpy()
    x_test = ((x_test - mean) / sd).to_numpy()

    players = pd.Index(train.player_id.unique())
    index = players.get_indexer(train.player_id)
    known = players.get_indexer(test.player_id)  # -1 for hitters not seen in training

    with pm.Model():
        alpha = pm.Normal("alpha", 0, 0.05)
        beta = pm.Normal("beta", 0, 0.03, shape=len(features))
        player_sd = pm.HalfNormal("player_sd", 0.03)
        z = pm.Normal("z", 0, 1, shape=len(players))
        talent_sd = pm.HalfNormal("talent_sd", 0.03)
        pa_sd = pm.HalfNormal("pa_sd", 0.6)
        mu = alpha + pm.math.dot(x_train, beta) + player_sd * z[index]
        sigma = pm.math.sqrt(talent_sd**2 + pa_sd**2 / train.next_pa.to_numpy())
        pm.Normal("y", mu, sigma, observed=(train.next_iso - train.lg_iso).to_numpy())
        trace = pm.sample(2000, tune=3000, chains=4, target_accept=0.99, random_seed=7, progressbar=False)

    summary = az.summary(trace, var_names=["alpha", "beta", "player_sd", "talent_sd", "pa_sd"])
    print(f"\n{features}\n{summary}")
    print("divergences:", int(trace.sample_stats["diverging"].sum()))

    post = az.extract(trace)
    rng = np.random.default_rng(7)
    draws = post["alpha"].values[None, :] + x_test @ post["beta"].values
    effect = rng.standard_normal((len(test), draws.shape[1])) * post["player_sd"].values
    seen = known >= 0
    effect[seen] = post["z"].values[known[seen]] * post["player_sd"].values
    sigma = np.sqrt(post["talent_sd"].values**2 + post["pa_sd"].values**2 / test.next_pa.to_numpy()[:, None])
    return test.lg_iso.to_numpy()[:, None] + draws + effect + rng.normal(0, sigma)


def pick_shrinkage(frame):
    return min(SHRINK_PA, key=lambda k: score("", frame.next_iso, shrunk_iso(frame, k), frame.next_pa)["rmse"])


def project(pairs, season=2026, pa=500):
    """Refit on every pair and project the following season, assuming `pa` plate appearances."""
    now = current_season(season).assign(next_pa=pa)
    k = pick_shrinkage(pairs)
    with_speed = bayes(pairs, now, ["shrunk", "age", "bat_speed"], k)
    without = bayes(pairs, now, ["shrunk", "age"], k)
    return now[["player_id", "name", "age", "pa", "iso", "bat_speed"]].assign(
        projected_iso=with_speed.mean(axis=1),
        low_80=np.quantile(with_speed, 0.1, axis=1),
        high_80=np.quantile(with_speed, 0.9, axis=1),
        without_bat_speed=without.mean(axis=1),
    )


def main():
    pairs = load()
    train = pairs[pairs.season < TEST_SEASON]
    test = pairs[pairs.season == TEST_SEASON]
    print(f"train rows: {len(train)}, test rows: {len(test)}")

    # Shrinkage strength is chosen on training seasons, never on the test season.
    k = pick_shrinkage(train)
    print("shrinkage PA:", k)

    truth, weight = test.next_iso.to_numpy(), test.next_pa.to_numpy()
    results = [
        score("league average", truth, test.lg_iso, weight),
        score("last season ISO", truth, test.iso, weight),
        score("shrunk ISO", truth, shrunk_iso(test, k), weight),
    ]
    predictions = {}
    for name, features in [("bayes", ["shrunk", "age"]), ("bayes + bat speed", ["shrunk", "age", "bat_speed"])]:
        draws = bayes(train, test, features, k)
        low, high = np.quantile(draws, [0.1, 0.9], axis=1)
        predictions[name] = draws.mean(axis=1)
        row = score(name, truth, predictions[name], weight)
        row["coverage_80"] = np.mean((truth >= low) & (truth <= high))
        results.append(row)

    print("\n", pd.DataFrame(results).round(4).to_string(index=False))
    low, mid, high = rmse_gain(truth, predictions["bayes"], predictions["bayes + bat speed"], weight)
    print(f"\nRMSE gain from bat speed: {mid:.4f} (95% bootstrap interval {low:.4f} to {high:.4f})")

    out = ROOT / "results"
    pd.DataFrame(results).round(5).to_csv(out / "scores.csv", index=False)
    test.assign(shrunk=shrunk_iso(test, k), **predictions).round(5).to_csv(out / "test_predictions.csv", index=False)
    project(pairs).round(4).to_csv(out / "projections_2027.csv", index=False)


if __name__ == "__main__":
    main()
