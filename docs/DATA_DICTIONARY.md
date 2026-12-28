# Data Dictionary

The dictionary below records the nine local CSV table shapes. Column names and order were read from the actual CSV headers. Types are inferred from observed CSV values and the table-creation SQL for the marketing extension; they are not a live PostgreSQL catalog inspection. PostgreSQL primary and foreign key constraints for the five original tables could not be confirmed because this setup did not connect to the database and the project has no original DDL file. Keys and relationships marked “inferred” describe the data model and must be checked against the database before treating them as verified constraints.

## `users` — 40,000 rows (`Data/users.csv`)

| Column | Inferred type | Key / relationship |
|---|---|---|
| `user_id` | INTEGER | Candidate primary key; referenced by subscriptions, events, payments, experiment assignments, and marketing attribution |
| `signup_date` | DATE | — |
| `acquisition_channel` | TEXT | — |
| `country` | TEXT | — |
| `device` | TEXT | — |
| `pre_engagement_7d` | NUMERIC | — |

## `subscriptions` — 26,894 rows (`Data/subscriptions.csv`)

| Column | Inferred type | Key / relationship |
|---|---|---|
| `subscription_id` | INTEGER | Candidate primary key |
| `user_id` | INTEGER | Candidate foreign key to `users.user_id` |
| `plan` | TEXT | — |
| `monthly_price` | NUMERIC | — |
| `trial_start_date` | DATE | — |
| `paid_start_date` | DATE | — |
| `end_date` | DATE | — |
| `status` | TEXT | — |

## `events` — 303,012 rows (`Data/events.csv`)

| Column | Inferred type | Key / relationship |
|---|---|---|
| `user_id` | INTEGER | Candidate foreign key to `users.user_id`; no event identifier is present in this CSV header |
| `event_date` | DATE | — |
| `event_type` | TEXT | — |

## `payments` — 30,429 rows (`Data/payments.csv`)

| Column | Inferred type | Key / relationship |
|---|---|---|
| `payment_id` | INTEGER | Candidate primary key |
| `user_id` | INTEGER | Candidate foreign key to `users.user_id` |
| `payment_date` | DATE | — |
| `amount` | NUMERIC | — |

## `experiment_assignment` — 40,000 rows (`Data/experiment_assignment.csv`)

| Column | Inferred type | Key / relationship |
|---|---|---|
| `user_id` | INTEGER | Candidate primary key and foreign key to `users.user_id` |
| `experiment` | TEXT | Actual CSV field name; some existing SQL refers to `experiment_name`, which is not in this header |
| `variant` | TEXT | — |
| `assignment_date` | DATE | — |

## `marketing_campaigns` — 8 rows (`Data/synthetic_marketing/marketing_campaigns.csv`)

| Column | PostgreSQL type | Key / relationship |
|---|---|---|
| `campaign_id` | TEXT | Primary key |
| `campaign_name` | TEXT | — |
| `acquisition_channel` | TEXT | — |
| `platform` | TEXT | — |
| `campaign_objective` | TEXT | — |
| `campaign_start_date` | DATE | — |
| `campaign_end_date` | DATE | — |
| `currency` | TEXT | — |
| `data_origin` | TEXT | Synthetic provenance label |

## `campaign_performance_daily` — 674 rows (`Data/synthetic_marketing/campaign_performance_daily.csv`)

| Column | PostgreSQL type | Key / relationship |
|---|---|---|
| `campaign_id` | TEXT | Foreign key to `marketing_campaigns.campaign_id`; part of composite primary key |
| `report_date` | DATE | Part of composite primary key |
| `impressions` | BIGINT | — |
| `clicks` | BIGINT | — |
| `spend_usd` | NUMERIC(12,2) | — |
| `attributed_signups` | BIGINT | — |
| `data_origin` | TEXT | Synthetic provenance label |

## `user_campaign_attribution` — 40,000 rows (`Data/synthetic_marketing/user_campaign_attribution.csv`)

| Column | PostgreSQL type | Key / relationship |
|---|---|---|
| `user_id` | INTEGER | Primary key; foreign key to `users.user_id` |
| `acquisition_channel` | TEXT | — |
| `campaign_id` | TEXT | Nullable foreign key to `marketing_campaigns.campaign_id` |
| `attribution_date` | DATE | — |
| `attribution_method` | TEXT | — |
| `attribution_status` | TEXT | — |
| `revenue_eligible_30d` | BOOLEAN | — |
| `revenue_window_days` | INTEGER | — |

## `synthetic_marketing_assumptions` — 2 rows (`Data/synthetic_marketing/synthetic_marketing_assumptions.csv`)

| Column | PostgreSQL type | Key / relationship |
|---|---|---|
| `acquisition_channel` | TEXT | Primary key |
| `platform` | TEXT | — |
| `assumed_target_ctr` | NUMERIC | — |
| `assumed_click_to_signup_rate` | NUMERIC | — |
| `assumed_cpc_usd` | NUMERIC | — |
| `assumption_note` | TEXT | — |

## Relationship summary

- Original data model (inferred): `users.user_id` joins to `subscriptions.user_id`, `events.user_id`, `payments.user_id`, and `experiment_assignment.user_id`.
- Marketing extension: `marketing_campaigns.campaign_id` joins to `campaign_performance_daily.campaign_id` and nullable `user_campaign_attribution.campaign_id`.
- Marketing attribution joins to `users` by `user_id`; its channel is the recorded acquisition channel, while campaign assignments are explicitly synthetic.
- `synthetic_marketing_assumptions` is keyed by acquisition channel and has no enforced FK in the supplied DDL.

The project SQL currently checks `events.event_id` and `experiment_assignment.experiment_name`, but neither column exists in the corresponding actual CSV header. Resolve those query/schema references against the database before the related analyses; no missing columns are added here.
