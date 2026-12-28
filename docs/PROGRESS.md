# Project Progress

## Completed

- [x] Inspected the existing project files and preserved the original datasets and scripts.
- [x] Added the project README, analysis blueprint, data dictionary, methodology, dependency list, and ignore rules.
- [x] Initialized Git on `main` and configured `origin` as `https://github.com/ankitt994/subscription-product-analytics.git`.
- [x] Created the initial commit `ae078562b0236959b501f5309b6204cf0f7aae6f` and successfully pushed it to the personal GitHub repository on `main`.
- [x] Published 19 documentation and project files. No CSV files were committed or pushed.
- [x] Preserved the source dataset attribution and labelled the marketing extension as synthetic.
- [x] Documented the pgAdmin-verified original PostgreSQL columns, types, generated event identifier, CSV-to-database experiment column mapping, and key relationships.

## Pending

- [ ] Confirm permission or a license that allows redistribution of the original source CSVs before considering any public dataset upload.
- [x] Complete the A/B testing analysis for the October 2024 assignment cohort and publish the notebook at `notebooks/05_ab_testing.ipynb`.
- [x] Add the notebook's Python dependencies (SQLAlchemy, psycopg2-binary, SciPy, and Matplotlib) to `requirements.txt`.
- [ ] Complete the five remaining analysis modules, validate the outputs, and document findings and recommendations.

## Local data inventory

The local project has five original CSVs and four synthetic marketing CSVs. All CSVs are ignored by Git and absent from the public repository.

| Local file | Rows | Bytes |
|---|---:|---:|
| `Data/users.csv` | 40,000 | 1,451,342 |
| `Data/subscriptions.csv` | 26,894 | 1,416,460 |
| `Data/events.csv` | 303,012 | 7,459,224 |
| `Data/payments.csv` | 30,429 | 832,180 |
| `Data/experiment_assignment.csv` | 40,000 | 1,628,937 |
| `Data/synthetic_marketing/marketing_campaigns.csv` | 8 | 1,426 |
| `Data/synthetic_marketing/campaign_performance_daily.csv` | 674 | 35,597 |
| `Data/synthetic_marketing/user_campaign_attribution.csv` | 40,000 | 6,994,529 |
| `Data/synthetic_marketing/synthetic_marketing_assumptions.csv` | 2 | 452 |

Combined on-disk CSV size is 18,420,147 bytes (about 17.6 MiB). Redistribution permission, not GitHub file size, is the publication blocker.

## Findings and charts

### A/B testing — completed

- October 2024 assignment cohort: 3,854 users (A: 1,907; B: 1,947).
- Paid conversion: A = 17.93% (342); B = 19.26% (375).
- Observed difference (B − A): +1.33 percentage points; relative lift: +7.42%.
- Two-proportion z-test: z = 1.0580, p = 0.2900; not statistically significant at α = 0.05.
- 95% confidence interval for the difference: -1.13 to +3.78 percentage points.
- Interpretation: insufficient evidence to conclude that Variant B performs better. Random assignment was not independently verified from the available tables.

## Current GitHub state

The A/B testing notebook, README, requirements, and progress documentation are committed directly to the personal `main` branch. The public repository contains project code and documentation but no datasets.
