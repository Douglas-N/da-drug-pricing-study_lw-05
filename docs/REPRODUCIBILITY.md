# Reproducibility

## Environment

The original analysis was executed locally using Python 3.14
on macOS with Apple Silicon.

Create an isolated environment:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt

The original environment is recorded in requirements-lock.txt.

## Data acquisition

Open WIdO PharMaAnalyst and select the reporting years
2016 through 2025 individually.

For each year, export the following ATC groups:

- L01: Antineoplastic agents.
- L01FF: PD-1/PD-L1 inhibitors.

Select all five available indicators:

- Verordnungen
- Tagesdosen (DDD)
- Nettokosten
- Nettokosten je Verordnung
- Nettokosten je Tagesdosis

Keep the exported wirkst_export CSV files in the Downloads
directory expected by import_exports.py. Avoid unrelated
exports with matching filenames.

The ingestion script identifies the ATC group and year,
checks completeness and records SHA-256 file hashes.

## Execution

Run the scripts in order from the repository root:

    python import_exports.py
    python prepare_data.py
    python build_database.py
    python analyze.py
    python forecast.py
    python plot_results.py

Generated analytical data and the SQLite database are
stored locally under data/processed/.

All four analytical figures can be generated locally.

## Automated tests

    python -m pytest -q

Without the official exports, the synthetic integration
test exercises the full pipeline. The data-dependent
integrity test is skipped when processed source data
are unavailable.

## Forecasting methodology

Forecasting models are fitted separately for L01
classes and L01FF active substances.

Only previous-year expenditure, prescribed pack volume,
previous expenditure growth and the target year are
used as model inputs.

The models use log-transformed expenditure targets,
with inverse transformation for evaluation in euros.

Expanding-window evaluation covers 2022–2025.

The naive baseline uses the previous year's expenditure.
Model parameters are fixed rather than selected using
the evaluation outcomes.

MAE, RMSE and WAPE are reported.

## Data governance

The source exports are not included in this repository.
Users should consult the original data provider's
conditions before further redistribution or reuse.
