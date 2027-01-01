import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path("data/processed")
FIG = Path("figures")
FIG.mkdir(exist_ok=True)

plt.style.use("seaborn-v0_8-whitegrid")

market = pd.read_csv(ROOT / "annual_indicators.csv")
ranking = pd.read_csv(ROOT / "checkpoint_ranking.csv")

summary = json.loads(
    Path("results/analysis_summary.json").read_text()
)

benchmark = pd.DataFrame(json.loads(
    Path("results/forecast_metrics.json").read_text()
))

NAVY = "#23466A"
GREEN = "#16897E"
ORANGE = "#C47B39"


def save(fig, filename):
    fig.text(
        0.01, 0.01,
        "Source: WIdO PharMaAnalyst, 2016–2025; own analysis.",
        fontsize=8, color="gray"
    )
    fig.tight_layout(rect=(0, 0.05, 1, 0.98))
    fig.savefig(FIG / filename, dpi=220, bbox_inches="tight")
    plt.close(fig)


# Figure 1: expenditure trends

fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))

axes[0].plot(
    market.year, market.oncology_eur / 1e9,
    marker="o", color=NAVY, label="Antineoplastic agents"
)
axes[0].plot(
    market.year, market.checkpoint_eur / 1e9,
    marker="o", color=GREEN, label="PD-1/PD-L1 inhibitors"
)
axes[0].set_ylabel("Expenditure (EUR billion)")
axes[0].set_title("Oncology drug expenditure")
axes[0].legend()

axes[1].plot(
    market.year, market.checkpoint_share_pct,
    marker="o", color=GREEN
)
axes[1].set_ylabel("Share of oncology expenditure (%)")
axes[1].set_title("PD-1/PD-L1 expenditure share")

for ax in axes:
    ax.set_xticks(market.year)
    ax.tick_params(axis="x", rotation=45)

save(fig, "expenditure_trends.png")


# Figure 2: expenditure and cost intensity

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

ordered = ranking.sort_values("net_expenditure_eur")
axes[0].barh(
    ordered.name,
    ordered.net_expenditure_eur / 1e6,
    color=NAVY
)
axes[0].set_xlabel("Expenditure (EUR million)")
axes[0].set_title("PD-1/PD-L1 expenditure, 2025")

ordered = ranking.sort_values("cost_per_prescription_eur")
axes[1].barh(
    ordered.name,
    ordered.cost_per_prescription_eur,
    color=GREEN
)
axes[1].set_xlabel("Mean cost per prescribed pack (EUR)")
axes[1].set_title("Cost intensity, 2025")

save(fig, "checkpoint_expenditure_ranking.png")


# Figure 3: cost-volume decomposition

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

for ax, period, scale, unit in [
    (axes[0], "2016_2025", 1e9, "billion"),
    (axes[1], "2024_2025", 1e6, "million")
]:
    data = summary[f"decomposition_{period}"]
    x = np.arange(2)

    for offset, field, label, color in [
        (-0.25, "volume_effect_eur", "Volume", NAVY),
        (0, "average_unit_cost_effect_eur", "Unit cost", GREEN),
        (0.25, "expenditure_change_eur", "Net change", ORANGE)
    ]:
        ax.bar(
            x + offset,
            [data[k][field] / scale for k in ["oncology", "checkpoint"]],
            0.25, label=label, color=color
        )

    ax.axhline(0, color="gray", linewidth=1)
    ax.set_xticks(x, ["Antineoplastics", "PD-1/PD-L1"])
    ax.set_ylabel(f"Contribution (EUR {unit})")
    ax.set_title(period.replace("_", "–"))
    ax.legend(fontsize=8)

save(fig, "cost_volume_decomposition.png")


# Figure 4: forecasting benchmark

fig, ax = plt.subplots(figsize=(9, 5))

order = ["naive", "linear", "ridge", "random_forest"]
x = np.arange(4)

for offset, scope, label, color in [
    (-0.18, "L01", "Antineoplastics", NAVY),
    (0.18, "L01FF", "PD-1/PD-L1", GREEN)
]:
    values = (
        benchmark[benchmark.scope == scope]
        .set_index("model")
        .loc[order, "WAPE_pct"]
    )

    bars = ax.bar(
        x + offset, values, 0.36,
        label=label, color=color
    )

    ax.bar_label(bars, fmt="%.1f", fontsize=9, padding=3)

ax.set_xticks(x, ["Naive", "Linear", "Ridge", "Random Forest"])
ax.set_ylabel("WAPE (%) — lower is better")
ax.set_title("Temporal forecasting benchmark, 2022–2025")
ax.set_ylim(0, benchmark.WAPE_pct.max() * 1.2)
ax.legend()

save(fig, "forecast_benchmark.png")

print("Four figures generated successfully.")
