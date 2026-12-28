# Subscription Product Analytics

## Project overview

This portfolio case study examines the subscription customer lifecycle: acquisition, conversion, engagement, retention, churn, revenue, experimentation, and simulated paid marketing. The goal is to answer product and growth questions with a reproducible PostgreSQL and Python workflow.

## Business problem

A subscription product needs to understand which channels acquire users, where users drop out before paying, how engagement and retention vary by cohort, what revenue and churn look like, whether an experiment changed paid conversion, and how simulated paid campaigns compare.

## Dataset

The local `Data/` directory contains five original subscription-product CSV files and four clearly labelled synthetic marketing extension files. The original files have the following observed record counts: users 40,000; subscriptions 26,894; events 303,012; payments 30,429; experiment assignments 40,000. Marketing files contain 8 campaigns, 674 daily campaign records, 40,000 attribution records, and 2 assumption records.

The source data appears to match the files described in [Naveen Raj Kanagaraj's public portfolio repository](https://github.com/naveen-raj-kanagaraj/subscription-product-analytics). That repository describes the subscription dataset as synthetic. No license file or explicit redistribution grant was found in the local project or the repository landing page during setup. Keep the CSVs local until redistribution permission is confirmed. This project preserves attribution and does not claim authorship of the source dataset. The four marketing CSVs were generated locally for this project; campaign performance and mapping are synthetic, not observed advertising results.

## Technology stack

- PostgreSQL and SQL for data modelling and analysis
- Python, Pandas, and NumPy for validation and analysis
- SciPy for statistical methods and Matplotlib for visualisations when those modules are implemented
- pgAdmin for database work

The current Python scripts import Pandas and NumPy. SciPy and Matplotlib are planned for the analysis modules and are not listed as current requirements yet.

## Analysis modules

1. Acquisition analysis
2. Funnel and conversion analysis
3. Engagement and cohort retention
4. Churn and revenue
5. A/B testing and statistical validation
6. Synthetic marketing performance

Detailed questions, methods, required tables, and deliverables are in [docs/PROJECT_BLUEPRINT.md](docs/PROJECT_BLUEPRINT.md). Findings will be added only after analyses are run and checked; no findings are claimed at setup.

## Project structure

```text
Subscription_Product_Analytics/
├── Data/                              # 5 original CSVs
│   └── synthetic_marketing/           # 4 synthetic CSVs
├── docs/
│   ├── DATA_DICTIONARY.md
│   ├── METHODOLOGY.md
│   ├── PROJECT_BLUEPRINT.md
│   └── PROGRESS.md
├── outputs/figures/                   # Reserved for data-backed charts
├── notebooks/                         # Reserved for future analysis notebooks
├── sql/                               # Reserved for future organised SQL
├── 01_*.py, 02_*.py, 03_*.py          # Existing audit and analysis scripts
├── *.sql                              # Existing SQL scripts, kept at original paths
├── README.md
├── requirements.txt
└── .gitignore
```

Existing scripts remain at their original paths so their relative data-file references continue to work. `sql/`, `notebooks/`, and `outputs/figures/` are prepared for future work; nothing has been moved or regenerated.

## Reproducing the current local checks

1. Use Python 3 and install the dependencies listed in `requirements.txt`.
2. Run scripts from the project root so their existing `Data/...` paths resolve.
3. The audit scripts read local CSVs. The synthetic marketing generator is present but should not be run as part of setup because the generated files already exist.
4. SQL files are intended for a PostgreSQL database with the corresponding tables. This setup did not connect to or modify PostgreSQL. Database credentials must be supplied locally by the project owner, never committed.

## Key findings

Pending. The six analysis modules have not been started, and no charts or analytical findings have been created for this setup task.

## Licensing and GitHub

The local Git repository uses the personal remote `https://github.com/ankitt994/subscription-product-analytics.git` on branch `main`. The initial files are staged for owner review; no commit or push has been made. The original source's redistribution license remains unverified, so CSV uploads are blocked pending permission or a clearly applicable license. See [docs/PROGRESS.md](docs/PROGRESS.md) for current status.
