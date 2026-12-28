# Project Progress

## Completed setup work

- [x] Inspected all local files and nested folders without deleting, renaming, moving, or regenerating existing files.
- [x] Identified five original data CSVs and four synthetic marketing CSVs; captured current row counts and file sizes in the setup report.
- [x] Added project README, blueprint, data dictionary, methodology, dependency list, and Git ignore rules.
- [x] Added reserved `sql/`, `notebooks/`, and `outputs/figures/` directories; existing scripts remain at their original paths.
- [x] Added marketing table DDL in `04_marketing_tables_import.sql` in the previous task.
- [x] Initialized local Git on `main` and configured `origin` to the owner's personal repository; confirmed the public repository page is empty.
- [x] Staged documentation, requirements, ignore rules, and existing SQL/Python project files. No CSV files are staged.
- [x] Scanned staged source/docs for credential and local-path patterns; no credentials or machine-specific paths were found.
- [x] Recorded unresolved dataset redistribution permission.
- [x] No analysis modules, database operations, chart generation, dataset changes, or Git pushes were performed.

## Pending

- [ ] Owner confirms permission/license for public redistribution of the five original CSVs and derived attribution CSV; until then, keep all CSVs out of a public GitHub repository.
- [ ] Owner reviews staged files and diff, then approves the initial commit and push.
- [ ] Verify original PostgreSQL DDL/catalog outside this setup workflow when database work is authorized; this task did not connect.
- [ ] Reconcile existing SQL references to `events.event_id` and `experiment_assignment.experiment_name` with actual source headers/schema.
- [ ] Complete Modules 1–6 only when the owner directs analysis work.
- [ ] Add SciPy and Matplotlib to requirements when analysis code actually uses them.

## Files created in setup

- `README.md`
- `docs/PROJECT_BLUEPRINT.md`
- `docs/DATA_DICTIONARY.md`
- `docs/METHODOLOGY.md`
- `docs/PROGRESS.md`
- `requirements.txt`
- `.gitignore`

## Current findings

No new analytical findings. The original source repository's published claims are not treated as findings for this local project.

## Local data inventory snapshot

| File | Rows | Bytes |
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

Combined CSV size: 18,420,147 bytes (about 17.6 MiB), with no single file near GitHub's 100 MiB per-file limit. License/redistribution status, rather than size, is the current upload blocker. This snapshot reports on-disk sizes and does not imply upload permission.

## Daily GitHub update readiness

The local repository and personal remote are configured. Daily source/documentation updates are ready after the owner reviews and approves the initial commit/push. CSV publication remains blocked until redistribution permission is confirmed. No commit or push has occurred.
