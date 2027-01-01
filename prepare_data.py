import csv
import json
from pathlib import Path

import pandas as pd

RAW = Path("data/raw")
OUT = Path("data/processed")
OUT.mkdir(parents=True, exist_ok=True)

FIELDS = {
    "prescription_packs": (3, 1000),
    "prescriptions_yoy_pct": (4, 1),
    "net_expenditure_eur": (5, 1000),
    "expenditure_yoy_pct": (6, 1),
    "defined_daily_doses": (7, 1000),
    "ddd_yoy_pct": (8, 1),
    "cost_per_prescription_eur": (9, 1),
    "cost_per_ddd_eur": (10, 1)
}


def parse_number(value):
    value = value.strip().replace("\xa0", "").replace(" ", "")

    if value in ("", "-", "–", "—", "k.A.", "n.a.", "NA", "?"):
        return None

    return float(value.replace(".", "").replace(",", "."))


def parse_metrics(row):
    metrics = {}

    for name, (position, multiplier) in FIELDS.items():
        value = parse_number(row[position])
        metrics[name] = (
            value * multiplier if value is not None else None
        )

    return metrics


def main():
    observations = []
    totals = []

    for file in sorted(RAW.glob("L01*.csv")):
        scope, year = file.stem.split("_")
        year = int(year)

        with file.open(encoding="latin-1", newline="") as f:
            reader = csv.reader(f, delimiter=";")
            header = next(reader)

            if len(header) != 11 or header[2] != "ATC-Code":
                raise ValueError(f"Unexpected schema: {file.name}")

            for row in reader:
                if len(row) != 11:
                    continue

                name, row_year, code = (
                    value.strip() for value in row[:3]
                )

                if code:
                    if int(row_year) != year:
                        raise ValueError(f"Year mismatch: {file.name}")

                    observations.append({
                        "scope": scope,
                        "year": year,
                        "atc_code": code,
                        "name": name,
                        **parse_metrics(row)
                    })

                elif name in ("Summe", "Gesamt GKV"):
                    totals.append({
                        "scope": scope,
                        "year": year,
                        "total_type": (
                            "group_total" if name == "Summe"
                            else "gkv_total"
                        ),
                        **parse_metrics(row)
                    })

    df = pd.DataFrame(observations)
    summary = pd.DataFrame(totals)

    keys = ["scope", "year", "atc_code"]

    if df.duplicated(keys).any():
        raise ValueError("Duplicate observations detected.")

    if df["net_expenditure_eur"].isna().any():
        raise ValueError("Missing expenditure values.")

    if (df["net_expenditure_eur"] < 0).any():
        raise ValueError("Negative expenditure values.")

    if summary.duplicated(
        ["scope", "year", "total_type"]
    ).any():
        raise ValueError("Duplicate annual totals.")

    checks = []

    for (scope, year), group in df.groupby(["scope", "year"]):
        reference = summary.loc[
            (summary["scope"] == scope)
            & (summary["year"] == year)
            & (summary["total_type"] == "group_total"),
            "net_expenditure_eur"
        ]

        if len(reference) != 1:
            raise ValueError(f"Missing total: {scope}, {year}")

        difference = abs(
            group["net_expenditure_eur"].sum()
            - reference.iloc[0]
        )

        tolerance = 50 * (len(group) + 1) + 1

        checks.append({
            "scope": scope,
            "year": int(year),
            "difference_eur": round(float(difference), 2),
            "within_rounding_tolerance": bool(
                difference <= tolerance
            )
        })

    df = df.sort_values(keys)
    df.to_csv(OUT / "observations.csv", index=False)

    summary.to_csv(
        OUT / "annual_totals.csv", index=False
    )

    report = {
        "observations": len(df),
        "annual_total_records": len(summary),
        "years": sorted(df["year"].unique().tolist()),
        "records_by_scope": df.groupby("scope").size().to_dict(),
        "unique_atc_codes_by_scope": df.groupby(
            "scope"
        )["atc_code"].nunique().to_dict(),
        "missing_values": df.isna().sum().to_dict(),
        "expenditure_reconciliation": checks
    }

    report["all_totals_reconciled"] = all(
        c["within_rounding_tolerance"] for c in checks
    )

    (OUT / "quality_report.json").write_text(
        json.dumps(report, indent=2)
    )

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
