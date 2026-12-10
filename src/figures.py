"""Draw the README figures from the files written by model.py."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from data import ROOT

BLUE, GRAY, INK, MUTED, GRID, SURFACE = "#2a78d6", "#b9b8b2", "#0b0b0b", "#52514e", "#e5e4df", "#fcfcfb"
LABELS = {
    "league average": "League average",
    "last season ISO": "Last season's ISO",
    "shrunk ISO": "Shrunk ISO",
    "bayes": "Bayesian: ISO + age",
    "bayes + bat speed": "Bayesian: ISO + age + bat speed",
}


def canvas(title, subtitle, size):
    figure, axis = plt.subplots(figsize=size, dpi=180, facecolor=SURFACE)
    axis.set_facecolor(SURFACE)
    axis.spines[["top", "right", "left", "bottom"]].set_visible(False)
    axis.tick_params(length=0, colors=MUTED, labelsize=9)
    figure.text(0.02, 0.95, title, fontsize=13, fontweight="bold", color=INK)
    figure.text(0.02, 0.885, subtitle, fontsize=9, color=MUTED)
    return figure, axis


def errors():
    scores = pd.read_csv(ROOT / "results" / "scores.csv")
    figure, axis = canvas("Bat speed lowers projection error", "RMSE on 2026 ISO, 353 hitters. Shorter is better.", (8, 3.6))
    colors = [BLUE if m == "bayes + bat speed" else GRAY for m in scores.model]
    axis.barh([LABELS[m] for m in scores.model], scores.rmse, color=colors, height=0.6)
    for y, value in enumerate(scores.rmse):
        axis.text(value + 0.0006, y, f"{value:.4f}", va="center", fontsize=9, color=INK)
    axis.invert_yaxis()
    axis.set_xlim(0, 0.056)
    axis.set_xticks([])
    figure.subplots_adjust(left=0.32, right=0.98, top=0.82, bottom=0.04)
    figure.savefig(ROOT / "results" / "figures" / "model_error.png")


def signal():
    test = pd.read_csv(ROOT / "results" / "test_predictions.csv")
    missed = test.next_iso - test.shrunk
    figure, axis = canvas(
        "Slow swingers fall short of their past power",
        "2026 ISO minus the shrunk-ISO projection, by 2025 bat speed. Dots are hitters; blue marks are fifths.",
        (8, 4.6),
    )
    axis.scatter(test.bat_speed, missed, s=14, color=GRAY, alpha=0.6, linewidths=0)
    groups = pd.qcut(test.bat_speed, 5)
    x = test.bat_speed.groupby(groups, observed=True).mean()
    y = (missed * test.next_pa).groupby(groups, observed=True).sum() / test.next_pa.groupby(groups, observed=True).sum()
    axis.plot(x, y, color=BLUE, linewidth=2, marker="o", markersize=8, markeredgecolor=SURFACE, markeredgewidth=2)
    axis.axhline(0, color=MUTED, linewidth=0.8)
    axis.grid(color=GRID, linewidth=0.6)
    axis.set_axisbelow(True)
    axis.set_xlabel("2025 average bat speed (mph)", color=MUTED, fontsize=9)
    axis.set_ylabel("ISO above projection", color=MUTED, fontsize=9)
    figure.subplots_adjust(left=0.1, right=0.98, top=0.82, bottom=0.12)
    figure.savefig(ROOT / "results" / "figures" / "bat_speed_signal.png")
    print("PA-weighted miss by bat speed fifth:", np.round(y.to_numpy(), 4))


if __name__ == "__main__":
    (ROOT / "results" / "figures").mkdir(parents=True, exist_ok=True)
    errors()
    signal()
