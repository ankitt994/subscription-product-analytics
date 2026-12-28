# Synthetic Marketing Extension — Subscription Product Analytics

## What this extension does

This extension adds a small, clearly labelled synthetic marketing layer to the existing subscription product dataset. It is designed to practise acquisition and campaign-performance analysis while preserving the original product data.

It reads these existing files from `data/`:

- `users.csv`
- `subscriptions.csv`
- `payments.csv`

It does **not** modify those files.

## Why the marketing data is synthetic

The original dataset does not contain campaign IDs, ad impressions, ad clicks, advertising-platform spend, or observed ad-touch attribution. Those facts cannot be recovered from signup channel, subscriptions, or payments alone.

Therefore:

- User IDs, signup dates, acquisition channels, subscription statuses, and payment records come from the existing source CSVs.
- Campaign names and campaign IDs are synthetic.
- Impressions, clicks, and spend are generated using the assumptions in `synthetic_marketing_assumptions.csv`.
- The mapping from an existing `acquisition_channel` to a quarterly campaign is a synthetic single-touch mapping. It is **not** real observed click-level attribution.

Do not describe these generated campaign metrics as actual company or platform results.

## Campaign scope

The first version models paid-media campaigns for:

- Paid Search
- Social

Organic, Referral, and Email remain available for channel-level funnel analysis using the original `users.csv` and `subscriptions.csv`. They are not assigned paid-media spend in this extension, so paid-media CAC/ROAS comparisons should not include them.

## Files generated

The script creates `data/synthetic_marketing/` containing:

1. `marketing_campaigns.csv` — quarterly campaign metadata.
2. `campaign_performance_daily.csv` — daily synthetic impressions, clicks, spend, and signup counts.
3. `user_campaign_attribution.csv` — maps existing users in the eligible paid-channel cohort to synthetic campaign IDs.
4. `synthetic_marketing_assumptions.csv` — the explicit CTR, click-to-signup, and CPC assumptions used by the generator.

## 30-day revenue window

Campaign comparisons use a 30-day post-signup revenue window.

The generator derives the eligible signup period from the actual payment date coverage:

- Cohort start = earliest payment date in `payments.csv`.
- Cohort end = latest payment date minus 30 days.

This ensures every included signup has a full 30-day observation window within the available payment data. With the audited source date coverage (15 Jan 2024 to 15 Jan 2025), this should produce a signup cohort from 15 Jan 2024 to 16 Dec 2024.

Revenue must be calculated by joining attributed users to the original `payments.csv` and summing payments from signup date through 30 days after signup. Paying customers for the 30-day CAC denominator should be distinct users with at least one payment in that same window.

## Metric definitions

- CTR = clicks / impressions.
- CPC = spend / clicks.
- Click-to-signup conversion = attributed signups / clicks.
- 30-day paid CAC = campaign spend for the eligible acquisition cohort / distinct users with a first payment within 30 days of signup.
- 30-day ROAS = attributed payment revenue in the first 30 days / campaign spend for the same eligible acquisition cohort.

ROAS is revenue divided by ad spend. It is not profit.

## ROI limitation

The source data does not include cost of goods sold, gross margin, operating expenses, or sales-team costs. Therefore, this extension does not claim to calculate true profit-based marketing ROI. A later scenario analysis can show how ROI changes under explicitly labelled gross-margin assumptions, but those assumptions must not be presented as observed facts.

## Run instructions

1. Put `generate_synthetic_marketing_data.py` in the project root (the same level as the `data/` folder).
2. Confirm the three source CSVs listed above are in `data/`.
3. Install dependencies if needed:

   ```bash
   python -m pip install pandas numpy
   ```

4. Run:

   ```bash
   python generate_synthetic_marketing_data.py
   ```

5. Confirm the four output CSVs appear in `data/synthetic_marketing/`.

The script uses a fixed random seed, checks key relationships, and stops if it finds duplicate IDs, orphan users, unexpected payment/subscription relationships, or signup reconciliation failures.
