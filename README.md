# High-Cost Oncology Drugs in Germany

## Interactive Dashboard

[Explore the oncology expenditure analytics dashboard](https://oncology-expenditure-de-2016-25.aridbutton256.chatgpt.site)


[![Pharmaceutical Analytics Tests](https://github.com/Douglas-N/da-drug-pricing-study_lw-05/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Douglas-N/da-drug-pricing-study_lw-05/actions/workflows/tests.yml)

**Real-World Expenditure Analytics and Predictive Modelling**

Research portfolio project by Douglas Norberto, PhD.

## Overview

A reproducible pharmaceutical analytics project investigating
oncology drug expenditure, expenditure concentration and
forecasting performance in Germany.

The study focuses on antineoplastic agents and PD-1/PD-L1
immune checkpoint inhibitors within the German statutory
health insurance (GKV) system.

## Research data

- Source: WIdO PharMaAnalyst.
- Observation period: 2016–2025.
- 20 annual source exports.
- 129 aggregated analytical observations.
- Seven antineoplastic classes and eight checkpoint inhibitors.
- All 20 expenditure reconciliation checks passed.
- No missing numerical values in the analytical observations.

The records represent annual pharmaceutical aggregates,
not individual patients or individual clinical outcomes.

## Analytical workflow

1. Source data acquisition and provenance verification.
2. Numerical normalization and quality control.
3. SQLite database integration and SQL queries.
4. Expenditure trends and concentration analysis.
5. Volume and average unit-cost decomposition.
6. Temporal forecasting benchmarks.
7. Visualization and automated testing.

## Key findings

Between 2016 and 2025:

- Overall statutory pharmaceutical expenditure increased by 68.0%.
- Antineoplastic expenditure increased by 114.9%.
- PD-1/PD-L1 expenditure increased by 735.3%.
- Checkpoint inhibitors accounted for approximately 42.5% of
  the increase in antineoplastic expenditure.
- Pembrolizumab and nivolumab represented 75.2% of checkpoint
  inhibitor expenditure in 2025.

Between 2024 and 2025, checkpoint inhibitor expenditure fell
by 1.8%, while antineoplastic expenditure increased by 4.6%.

The cost-volume decomposition indicated that declining
prescribed pack volumes outweighed increasing average
unit costs within the checkpoint inhibitor group.

These findings describe aggregate expenditure patterns.
They do not establish changes in patient access, negotiated
prices or treatment effectiveness.

## High-cost oncology context

A German G-BA assessment published in 2025 estimated annual
pembrolizumab drug costs of approximately EUR 81,439 per
patient for a specific indication.

This illustrates the economic relevance of modern cancer
immunotherapies. Such indication-specific treatment costs
are not directly comparable with the average costs per
prescribed pack in the PharMaAnalyst dataset.

Hospital-based therapies, including CAR-T cell treatments,
require additional data sources and are not systematically
covered by this study.

## Forecasting benchmark

Four approaches were evaluated using expanding-window
temporal backtesting for 2022–2025.

| Model | Antineoplastics WAPE | Checkpoint inhibitors WAPE |
|---|---:|---:|
| Naive baseline | 5.96% | 8.93% |
| Linear regression | 7.47% | 32.80% |
| Ridge regression | 7.70% | 35.20% |
| Random forest regression | 14.46% | 24.74% |

WAPE: Weighted Absolute Percentage Error (lower is better).

![Forecasting benchmark](figures/forecast_benchmark.png)

The historical baseline outperformed the more complex
models in both analytical groups. This result highlights
the importance of temporal validation, appropriate
baselines and dataset size when assessing pharmaceutical
expenditure forecasts.

Only observations with available prior-year records were
evaluated. New market entries are not forecast.

## Reproducibility

Implemented in Python using Pandas, NumPy, scikit-learn,
SQLite and Matplotlib.

Nine automated tests passed locally, including an
end-to-end integration test using synthetic data.

GitHub Actions runs the automated test suite on Linux.

See [reproducibility instructions](docs/REPRODUCIBILITY.md).

## Limitations

- Aggregated, predominantly outpatient statutory insurance data.
- Limited number of annual observations.
- Coverage depends on the source's annual market selection.
- Nominal expenditure, without inflation adjustment.
- Average cost per pack is not the price of an administered dose.
- Cost-volume decomposition is descriptive, not causal.
- No patient-level outcomes or negotiated reimbursement data.
- Retrospective forecasting does not establish prospective accuracy.

## Development Roadmap

### v0.1.0 — Scientific analytics release

Real-world data integration, quality checks, pharmaceutical
expenditure analysis, forecasting benchmarks and automated
testing.

### v0.2.0 — Planned: Automated data acquisition

- Investigate supported pharmaceutical data APIs.
- Implement authorized, automated source integration.
- Establish scheduled data ingestion and quality monitoring.
- Extend high-cost treatment and reimbursement analyses.

### v0.3.0 — Planned: AWS cloud integration

- Amazon S3 for structured data storage.
- AWS Lambda for suitable automated processing tasks.
- Amazon EventBridge for scheduled workflow execution.
- Scalable and reproducible pharmaceutical analytics.

Future functionality is not presented as implemented.

## Sources and references

- [WIdO PharMaAnalyst](https://arzneimittel.wido.de/PharMaAnalyst)
- [WIdO methodology and information](https://www.wido.de/publikationen-produkte/analytik/pharmaanalyst/)
- [G-BA pembrolizumab assessment, 2025](https://www.g-ba.de/downloads/40-268-12441/2025-10-16_AM-RL-XII_Pembrolizumab_D-1183_ZD.pdf)
- [ATC/DDD classification](https://atcddd.fhi.no/atc_ddd_index/)
- [Scikit-learn documentation](https://scikit-learn.org/stable/)
- [SQLite documentation](https://www.sqlite.org/docs.html)

## License and data governance

Project code: MIT.

Third-party data retain their original rights.
Source datasets and the local analytical database are not
redistributed. Reproduction requires independent acquisition
of the official source exports.

## Technical Documentation & Learning Resources

See the [technical reference guide](docs/TECHNICAL_REFERENCES.md) for official documentation of the programming languages, libraries, analytical methods and engineering tools used in this project.
