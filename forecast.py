import json
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path("data/processed")
RESULTS = Path("results")

FEATURES = [
    "log_previous_expenditure",
    "log_previous_packs",
    "previous_growth_transformed",
    "year"
]

df = pd.read_csv(ROOT / "observations.csv")

previous = df[[
    "scope", "atc_code", "year",
    "net_expenditure_eur",
    "prescription_packs",
    "expenditure_yoy_pct"
]].copy()

previous["year"] += 1

previous = previous.rename(columns={
    "net_expenditure_eur": "previous_expenditure",
    "prescription_packs": "previous_packs",
    "expenditure_yoy_pct": "previous_growth"
})

panel = df.merge(
    previous,
    on=["scope", "atc_code", "year"],
    how="inner",
    validate="one_to_one"
)

panel["log_previous_expenditure"] = np.log1p(
    panel.previous_expenditure
)

panel["log_previous_packs"] = np.log1p(
    panel.previous_packs
)

panel["previous_growth_transformed"] = np.arcsinh(
    panel.previous_growth / 100
)

predictions = []

for scope, data in panel.groupby("scope"):

    for year in range(2022, 2026):

        train = data[data.year < year]
        test = data[data.year == year]

        X_train = train[FEATURES]
        X_test = test[FEATURES]

        y_train = np.log1p(train.net_expenditure_eur)

        models = {
            "linear": make_pipeline(
                StandardScaler(), LinearRegression()
            ),
            "ridge": make_pipeline(
                StandardScaler(), Ridge(alpha=1.0)
            ),
            "random_forest": RandomForestRegressor(
                n_estimators=300,
                min_samples_leaf=2,
                random_state=42
            )
        }

        estimates = {
            "naive": test.previous_expenditure.to_numpy()
        }

        for name, model in models.items():
            model.fit(X_train, y_train)

            estimates[name] = np.maximum(
                np.expm1(model.predict(X_test)), 0
            )

        for method, values in estimates.items():

            for (_, row), prediction in zip(
                test.iterrows(), values
            ):
                predictions.append({
                    "scope": scope,
                    "year": year,
                    "atc_code": row.atc_code,
                    "model": method,
                    "actual_eur": row.net_expenditure_eur,
                    "predicted_eur": float(prediction)
                })

        print(
            f"{scope} | {year} | "
            f"train={len(train)} | test={len(test)}"
        )

pred = pd.DataFrame(predictions)
pred["error_eur"] = pred.predicted_eur - pred.actual_eur

metrics = []

for (scope, method), group in pred.groupby(
    ["scope", "model"]
):
    error = group.error_eur.to_numpy()

    metrics.append({
        "scope": scope,
        "model": method,
        "observations": len(group),
        "MAE_eur": float(np.mean(np.abs(error))),
        "RMSE_eur": float(np.sqrt(np.mean(error ** 2))),
        "WAPE_pct": float(
            100 * np.sum(np.abs(error))
            / group.actual_eur.sum()
        )
    })

benchmark = pd.DataFrame(metrics)

benchmark = benchmark.sort_values(
    ["scope", "WAPE_pct"]
)

pred.to_csv(
    ROOT / "forecast_predictions.csv", index=False
)

(RESULTS / "forecast_metrics.json").write_text(
    json.dumps(metrics, indent=2)
)

print("\nTemporal benchmark:")
print(benchmark.to_string(index=False))
