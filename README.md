# Subscription Product Analytics

## Project objective

Build an industry-oriented subscription product analytics case study using PostgreSQL, SQL, Python, Pandas, NumPy, statistics, and Matplotlib. The project examines how a subscription product acquires users, converts them to paying customers, retains them, loses customers, and generates revenue. It also evaluates an A/B experiment and a clearly labelled synthetic marketing extension.

## Business problem

Subscription teams need a consistent view of acquisition quality, funnel conversion, engagement and cohort retention, churn and revenue, experiment outcomes, and paid campaign efficiency. This project organizes those questions into six analysis modules and will add findings only after the analyses are run and validated.

## Analysis modules

1. **Acquisition:** monthly signups, channel mix, and initial engagement.
2. **Funnel and conversion:** signup-to-subscription and paid conversion by channel, device, and plan.
3. **Engagement and cohort retention:** repeat activity and retention by signup cohort.
4. **Churn and revenue:** paid-customer churn and payment revenue over time and by plan/channel.
5. **A/B testing:** assignment balance, paid conversion by variant, and statistical uncertainty.
6. **Synthetic marketing:** campaign clicks, signups, CTR, CPC, signup conversion, 30-day revenue, ROAS, and CAC.

The detailed questions and planned methods are in [docs/PROJECT_BLUEPRINT.md](docs/PROJECT_BLUEPRINT.md).

## Data and attribution

The original five subscription-product CSVs are **not included in this public repository**. The source dataset is credited to [Naveen Raj Kanagaraj's repository](https://github.com/naveen-raj-kanagaraj/subscription-product-analytics), which describes the dataset as synthetic. Redistribution permission has not been established, so this project does not publish those CSVs. Public availability at the source does not itself establish redistribution permission.

The marketing extension is also synthetic. Campaign names and IDs, impressions, clicks, spend, and the single-touch mapping from acquisition channel to campaign are simulated; they are not observed advertising-platform data. The assumptions are disclosed in `synthetic_marketing_assumptions.csv` when that local file is available. Do not present synthetic campaign outcomes as actual company results.

## Obtain the source data for local use

1. Visit the credited source repository and review its current dataset files and terms.
2. Download these five CSVs from the source repository's `data/` folder: `users.csv`, `subscriptions.csv`, `events.csv`, `payments.csv`, and `experiment_assignment.csv`.
3. In this local project folder, create `Data/` if needed and place the files at these exact paths:

   ```text
   Data/users.csv
   Data/subscriptions.csv
   Data/events.csv
   Data/payments.csv
   Data/experiment_assignment.csv
   ```

4. Keep the files local. Do not add or upload them to this repository unless redistribution permission is confirmed.

This project currently has the four generated marketing CSVs locally under `Data/synthetic_marketing/`; Git ignores all CSVs, so those files are not present on GitHub. Do not regenerate them as part of setup. The source generator and existing analysis scripts remain in the repository.

## Technology stack

- PostgreSQL and SQL for relational storage and analysis
- Python, Pandas, and NumPy for validation and analysis
- SciPy for statistical testing and confidence intervals
- Matplotlib for conversion-rate visualization
- SQLAlchemy and psycopg2-binary for connecting Python to PostgreSQL
- pgAdmin for database administration

Current Python scripts import Pandas and NumPy. SciPy and Matplotlib will be added to `requirements.txt` when analysis code uses them.

## Repository structure

This is the tracked structure on GitHub. CSVs and empty local folders are excluded.

```text
.
├── .gitignore
├── 01_audit_original_data.py
├── 01_data_exploration.sql
├── 02_acquisition_analysis.sql
├── 02_full_data_validation.py
├── 03_audit_synthetic_marketing.py
├── 03_corrected_sql_analysis.sql
├── 04_marketing_tables_import.sql
├── README.md
├── notebooks/
│   └── 05_ab_testing.ipynb
├── README_synthetic_marketing_extension.md
├── check_marketing_roi.py
├── docs/
│   ├── DATA_DICTIONARY.md
│   ├── METHODOLOGY.md
│   ├── PROJECT_BLUEPRINT.md
│   └── PROGRESS.md
├── generate_synthetic_marketing_data.py
├── requirements.txt
├── subscription_product_analytics_sql.sql
└── validate_marketing_data.py
```

## Reproduce local work

1. Use Python 3 and install the dependencies listed in `requirements.txt`.
2. Put the five original CSVs at the local `Data/` paths above.
3. Run existing Python scripts from the project root so their relative paths resolve.
4. Run SQL in the intended PostgreSQL database using credentials configured locally; never commit credentials or database configuration.

The A/B testing notebook is available at [notebooks/05_ab_testing.ipynb](notebooks/05_ab_testing.ipynb). It analyzes the October 2024 assignment cohort and reports a non-significant difference in paid conversion. Other analysis modules remain pending completion and validation.

## GitHub and licensing status

The project is maintained in the personal repository [ankitt994/subscription-product-analytics](https://github.com/ankitt994/subscription-product-analytics), on `main`. The initial setup commit was pushed successfully. These documentation corrections are local and have not been committed or pushed. The original CSVs remain excluded while redistribution permission is unresolved. See [docs/PROGRESS.md](docs/PROGRESS.md) for the current project state.
