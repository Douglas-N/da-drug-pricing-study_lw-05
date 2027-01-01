import csv
import json
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

from prepare_data import parse_number, parse_metrics

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("value, expected", [
    ("1.483.593,7", 1483593.7),
    ("2.200,50", 2200.50),
    ("-1,8", -1.8),
    ("0,0", 0.0),
    ("?", None),
    ("", None)
])
def test_german_number_format(value, expected):
    assert parse_number(value) == expected


def test_unit_conversion():
    row = [
        "Example", "2025", "L01FF01",
        "100,0", "2,0", "250.000,0",
        "3,0", "1000,0", "1,0", "2500,0", "250,0"
    ]

    metrics = parse_metrics(row)

    assert metrics["prescription_packs"] == 100000
    assert metrics["net_expenditure_eur"] == 250000000
    assert metrics["cost_per_prescription_eur"] == 2500


def test_synthetic_pipeline(tmp_path):
    downloads = tmp_path / "Downloads"
    downloads.mkdir()

    header = [
        "Wirkstoff", "Jahr", "ATC-Code",
        "Packs", "Change", "Expenditure", "Change",
        "DDD", "Change", "Unit cost", "DDD cost"
    ]

    for year in range(2016, 2026):
        t = year - 2016

        for scope in ["L01", "L01FF"]:

            if scope == "L01":
                items = [
                    ("Class A", "L01A", 10000 + t * 100),
                    ("Class F", "L01F", 50000 + t * 500)
                ]
            else:
                items = [
                    ("Drug A", "L01FF01", 5000 + t * 200),
                    ("Drug B", "L01FF02", 3000 + t * 100)
                ]

            file = downloads / f"wirkst_export-{scope}-{year}.csv"

            with file.open("w", encoding="latin-1", newline="") as f:
                writer = csv.writer(f, delimiter=";")
                writer.writerow(header)

                for name, code, expenditure in items:
                    writer.writerow([
                        name, year, code,
                        10, 0, expenditure, 0, 100, 0,
                        expenditure / 10, expenditure / 100
                    ])

                total = sum(item[2] for item in items)

                writer.writerow([
                    "Summe", 0, "", 20, 0,
                    total, 0, 200, 0, 0, 0
                ])

                writer.writerow([
                    "Gesamt GKV", year, "", 1000, 0,
                    1000000, 0, 10000, 0, 0, 0
                ])

                writer.writerow(["Synthetic test data"])

    env = os.environ.copy()
    env["HOME"] = str(tmp_path)
    env["MPLBACKEND"] = "Agg"
    env["MPLCONFIGDIR"] = str(tmp_path / "mpl")

    for script in [
        "import_exports.py",
        "prepare_data.py",
        "build_database.py",
        "analyze.py",
        "forecast.py",
        "plot_results.py"
    ]:
        result = subprocess.run(
            [sys.executable, str(ROOT / script)],
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True
        )
        assert result.returncode == 0, result.stderr + result.stdout

    report = json.loads(
        (tmp_path / "data/processed/quality_report.json").read_text()
    )

    assert report["observations"] == 40
    assert report["all_totals_reconciled"]

    metrics = json.loads(
        (tmp_path / "results/forecast_metrics.json").read_text()
    )

    assert len(metrics) == 8
    assert all(m["observations"] == 8 for m in metrics)
    assert all(m["WAPE_pct"] >= 0 for m in metrics)

    assert len(list((tmp_path / "figures").glob("*.png"))) == 4


@pytest.mark.skipif(
    not (ROOT / "data/processed/observations.csv").exists(),
    reason="Official source data not available"
)
def test_real_dataset_integrity():
    df = pd.read_csv(ROOT / "data/processed/observations.csv")

    assert len(df) == 129
    assert set(df.year) == set(range(2016, 2026))
    assert not df.duplicated(["scope", "year", "atc_code"]).any()
    assert df.net_expenditure_eur.notna().all()
    assert (df.net_expenditure_eur >= 0).all()

    report = json.loads(
        (ROOT / "data/processed/quality_report.json").read_text()
    )

    assert report["all_totals_reconciled"]
