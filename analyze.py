import json
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path("data/processed")
RESULTS = Path("results")
RESULTS.mkdir(exist_ok=True)


def growth(initial, final):
    return 100 * (final / initial - 1)


def cagr(initial, final, years):
    return 100 * ((final / initial) ** (1 / years) - 1)


def decomposition(initial, final, prefix):
    q0 = float(initial[f"{prefix}_packs"])
    q1 = float(final[f"{prefix}_packs"])

    e0 = float(initial[f"{prefix}_eur"])
    e1 = float(final[f"{prefix}_eur"])

    p0 = e0 / q0
    p1 = e1 / q1

    volume_effect = (q1 - q0) * (p1 + p0) / 2
    unit_cost_effect = (p1 - p0) * (q1 + q0) / 2

    return {
        "expenditure_change_eur": e1 - e0,
        "volume_effect_eur": volume_effect,
        "average_unit_cost_effect_eur": unit_cost_effect,
        "initial_cost_per_pack_eur": p0,
        "final_cost_per_pack_eur": p1
    }


with sqlite3.connect(ROOT / "pharma.sqlite") as db:
    market = pd.read_sql_query("""
        SELECT * FROM annual_market ORDER BY year
    """, db)

    ranking = pd.read_sql_query("""
        SELECT atc_code, name, net_expenditure_eur,
               prescription_packs, cost_per_prescription_eur,
               cost_per_ddd_eur
        FROM observations
        WHERE scope = 'L01FF'
          AND year = 2025
        ORDER BY net_expenditure_eur DESC
    """, db)

assert len(market) == 10

assert (market.checkpoint_eur <= market.oncology_eur).all()
assert (market.oncology_eur <= market.gkv_eur).all()

market["oncology_share_pct"] = (
    100 * market.oncology_eur / market.gkv_eur
)

market["checkpoint_share_pct"] = (
    100 * market.checkpoint_eur / market.oncology_eur
)

market["oncology_cost_per_pack"] = (
    market.oncology_eur / market.oncology_packs
)

market["checkpoint_cost_per_pack"] = (
    market.checkpoint_eur / market.checkpoint_packs
)

ranking["expenditure_share_pct"] = (
    100 * ranking.net_expenditure_eur
    / ranking.net_expenditure_eur.sum()
)

ranking["cumulative_share_pct"] = (
    ranking.expenditure_share_pct.cumsum()
)

first = market.iloc[0]
last = market.iloc[-1]
previous = market.iloc[-2]

summary = {
    "period": "2016-2025",
    "gkv_growth_pct": growth(first.gkv_eur, last.gkv_eur),
    "oncology_growth_pct": growth(
        first.oncology_eur, last.oncology_eur
    ),
    "checkpoint_growth_pct": growth(
        first.checkpoint_eur, last.checkpoint_eur
    ),
    "oncology_cagr_pct": cagr(
        first.oncology_eur, last.oncology_eur, 9
    ),
    "checkpoint_cagr_pct": cagr(
        first.checkpoint_eur, last.checkpoint_eur, 9
    ),
    "checkpoint_contribution_to_oncology_growth_pct": (
        100 * (last.checkpoint_eur - first.checkpoint_eur)
        / (last.oncology_eur - first.oncology_eur)
    ),
    "checkpoint_growth_2025_pct": growth(
        previous.checkpoint_eur, last.checkpoint_eur
    ),
    "oncology_growth_2025_pct": growth(
        previous.oncology_eur, last.oncology_eur
    ),
    "top_two_checkpoint_share_2025_pct": float(
        ranking.expenditure_share_pct.head(2).sum()
    ),
    "decomposition_2016_2025": {
        "oncology": decomposition(first, last, "oncology"),
        "checkpoint": decomposition(first, last, "checkpoint")
    },
    "decomposition_2024_2025": {
        "oncology": decomposition(previous, last, "oncology"),
        "checkpoint": decomposition(previous, last, "checkpoint")
    }
}

market.to_csv(
    ROOT / "annual_indicators.csv", index=False
)

ranking.to_csv(
    ROOT / "checkpoint_ranking.csv", index=False
)

(RESULTS / "analysis_summary.json").write_text(
    json.dumps(summary, indent=2)
)

print(json.dumps(summary, indent=2))

print("\nCheckpoint inhibitor expenditure ranking, 2025:")
print(ranking.to_string(index=False))
