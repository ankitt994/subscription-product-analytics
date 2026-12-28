# Methodology

## Current scope

This document establishes definitions and safeguards before analysis. No module results or charts have been produced in this setup task. The PostgreSQL types and original-table relationships documented in `DATA_DICTIONARY.md` are based on the schema verified in pgAdmin. The four marketing table definitions match the existing marketing import DDL.

## CSV headers and PostgreSQL schema

Use the original CSV headers when reading source files and the verified PostgreSQL column names when querying the database. Preserve the documented mappings: PostgreSQL generates `events.event_id`, which is absent from `events.csv`; `experiment_assignment.csv` uses `experiment`, which maps to PostgreSQL `experiment_assignment.experiment_name`. Do not treat a database-generated value as a source CSV value or change source headers to match database names.

## Metric definitions to apply

- **Monthly signups:** count users by calendar month of `signup_date`.
- **Initial engagement:** summarize `pre_engagement_7d` by acquisition channel, reporting missing values and distribution as well as a central estimate.
- **Subscription conversion:** distinct users with a subscription divided by the stated signup population.
- **Paid conversion:** distinct users meeting a declared payment/subscription definition divided by the stated eligible population. Do not divide payment transaction count by user count.
- **Monthly active retention:** distinct users with at least one qualifying event in a month after signup divided by the size of that signup cohort. State whether signup-month activity counts and how incomplete follow-up months are handled.
- **Churn:** define the paid-customer cohort and churn status/date rule before calculating a rate. The `subscriptions.status` field and `end_date` should be reconciled rather than assuming every ended subscription is churn.
- **Payment revenue:** sum `payments.amount` by `payment_date`; this is observed in the supplied synthetic dataset and is not automatically MRR or profit.
- **Experiment conversion:** one binary paid outcome per assigned user, analyzed by assigned variant (intent-to-treat). Check assignment balance and missing/outcome construction first.
- **Campaign CTR:** clicks / impressions. **CPC:** spend / clicks. **Signup conversion:** attributed signups / clicks. Handle zero denominators as undefined.
- **30-day ROAS:** attributed payment revenue in the specified 30-day window / eligible campaign spend. **30-day CAC:** eligible campaign spend / distinct users with a first payment in the same window. ROAS is revenue divided by spend, not profit.

## Statistical approach

Use descriptive counts, rates, and distributions first. For A/B conversion, state the hypotheses, unit of analysis, significance threshold, two-proportion method, confidence interval, and sample-ratio-mismatch check. Use SciPy only after adding it to dependencies and recording the chosen method. Segment comparisons are exploratory unless appropriately controlled; avoid causal claims from observational channel, device, plan, or cohort differences.

## Synthetic marketing assumptions and limits

Marketing campaign names/IDs, impressions, clicks, spend, and single-touch campaign mapping are synthetic. Attribution is derived from existing acquisition channels and is not observed ad-click attribution. Revenue windows use the explicit `revenue_eligible_30d` and `revenue_window_days` fields and must be joined to original payments with the same date window. Any computed marketing outcomes remain synthetic portfolio exercise results. The data does not contain gross margin, operating expense, or full campaign-platform evidence, so it cannot establish profit-based ROI or actual advertising performance.

## Data integrity and reproducibility

- Preserve source CSV values and headers.
- Record source row counts, nulls, duplicate keys, and join reconciliation with each module.
- Prevent fan-out when joining one-to-many events or payments to users.
- Keep query outputs and charts derived from actual source or database outputs; never use placeholder values as findings.
- Run existing scripts from the project root because they reference `Data/` relative to the current directory.
- Do not store database credentials in source, docs, shell history, or Git.

## Licensing and attribution

The original five CSVs match the table names and record counts described by Naveen Raj Kanagaraj's public portfolio repository. Its README describes the data as synthetic, but no explicit license was located. Attribution is recorded in the project README; public redistribution remains on hold pending explicit permission or verified licensing terms.
