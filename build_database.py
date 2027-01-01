import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path("data/processed")

observations = pd.read_csv(ROOT / "observations.csv")
totals = pd.read_csv(ROOT / "annual_totals.csv")

with sqlite3.connect(ROOT / "pharma.sqlite") as db:

    db.execute("DROP VIEW IF EXISTS annual_market")

    observations.to_sql(
        "observations", db,
        if_exists="replace", index=False
    )

    totals.to_sql(
        "annual_totals", db,
        if_exists="replace", index=False
    )

    db.execute("""
        CREATE UNIQUE INDEX idx_observations
        ON observations(scope, year, atc_code)
    """)

    db.execute("""
        CREATE UNIQUE INDEX idx_totals
        ON annual_totals(scope, year, total_type)
    """)

    db.execute("""
        CREATE VIEW annual_market AS
        SELECT
            a.year,
            a.net_expenditure_eur AS oncology_eur,
            b.net_expenditure_eur AS checkpoint_eur,
            g.net_expenditure_eur AS gkv_eur,
            a.prescription_packs AS oncology_packs,
            b.prescription_packs AS checkpoint_packs,
            g.prescription_packs AS gkv_packs,
            a.defined_daily_doses AS oncology_ddd,
            b.defined_daily_doses AS checkpoint_ddd
        FROM annual_totals a
        JOIN annual_totals b ON a.year = b.year
        JOIN annual_totals g ON a.year = g.year
        WHERE a.scope = 'L01'
          AND a.total_type = 'group_total'
          AND b.scope = 'L01FF'
          AND b.total_type = 'group_total'
          AND g.scope = 'L01'
          AND g.total_type = 'gkv_total'
    """)

    market = pd.read_sql_query("""
        SELECT
            year,
            ROUND(gkv_eur / 1e9, 3) AS gkv_billion,
            ROUND(oncology_eur / 1e9, 3) AS oncology_billion,
            ROUND(checkpoint_eur / 1e9, 3) AS checkpoint_billion,
            ROUND(100.0 * oncology_eur / gkv_eur, 2)
                AS oncology_share_pct,
            ROUND(100.0 * checkpoint_eur / oncology_eur, 2)
                AS checkpoint_share_pct
        FROM annual_market
        ORDER BY year
    """, db)

    print(market.to_string(index=False))

print("\nDatabase creation: OK")
