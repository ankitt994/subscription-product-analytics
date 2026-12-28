# Project Blueprint

This blueprint defines the six planned analysis modules. The modules are pending; the setup task does not execute them or assert results. For every module, final work should record the SQL file/query, Python artifact, generated charts, validated findings, interpretation, and recommendations in `docs/PROGRESS.md` and this file.

## Module 1: Acquisition Analysis

- **Business objective:** Describe signup volume and the quality of acquired users.
- **Questions:** How many users signed up each month? Which channels bring the most users? Which channels bring users with higher initial engagement?
- **Tables:** `users`.
- **SQL:** Monthly signup counts; channel counts; channel-level average/median `pre_engagement_7d` with null counts.
- **Python:** Read query outputs with Pandas; check totals and missing values; compare engagement summaries using NumPy.
- **Visualisations:** Monthly signup trend; acquisition channel comparison; engagement distribution by channel.
- **Statistics:** Descriptive summaries and uncertainty intervals if group comparisons are used; do not call a difference causal.
- **Interpretation/recommendations:** Relate scale and observed engagement to acquisition quality; recommendations pending actual results.
- **Status/findings:** Pending.

## Module 2: Funnel and Conversion Analysis

- **Business objective:** Locate signup-to-subscription and subscription-to-payment drop-off.
- **Questions:** How many users move from signup to subscription? How many subscription users become paying customers? Which channels have highest paid conversion? Does conversion differ by device or plan?
- **Tables:** `users`, `subscriptions`, `payments`.
- **SQL:** Build distinct-user funnel stages and channel/device/plan breakdowns. Define the denominator explicitly and prevent payment or event row multiplication in joins.
- **Python:** Reconcile stage counts and rates; calculate segment comparisons from query outputs.
- **Visualisations:** Conversion funnel; channel/device conversion comparison; plan comparison.
- **Statistics:** Confidence intervals for proportions; inferential tests only with stated assumptions and suitable independent units.
- **Interpretation/recommendations:** Identify the largest verified drop-off and actionable segments; pending actual results.
- **Status/findings:** Pending.

## Module 3: Engagement and Cohort Retention

- **Business objective:** Measure repeat product activity after signup and compare cohorts.
- **Questions:** How many users return after their signup month? What percentage remain active in subsequent months? Which signup cohorts show better retention?
- **Tables:** `users`, `events`.
- **SQL:** Derive signup month and distinct active user-months; calculate cohort-age retention with clearly stated observation windows.
- **Python:** Validate cohort denominators and monotonic observation coverage; format retention matrix.
- **Visualisations:** Cohort retention heatmap and retention curves.
- **Statistics:** Descriptive cohort comparison; account for right censoring and unequal follow-up before inferential comparisons.
- **Interpretation/recommendations:** Separate cohort maturity from actual retention differences; pending actual results.
- **Status/findings:** Pending.

## Module 4: Churn and Revenue Analysis

- **Business objective:** Describe observed subscription status and payment revenue patterns.
- **Questions:** What percentage of paid customers have churned? Which plans and acquisition channels have higher churn? How does payment revenue change month by month? Which plan contributes more revenue?
- **Tables:** `users`, `subscriptions`, `payments`.
- **SQL:** Define churn denominator and status/date rule; aggregate payment amount by month and plan without double counting; use signup channel from `users`.
- **Python:** Reconcile revenue totals and compare segments.
- **Visualisations:** Churn comparison; monthly revenue trend; plan-wise revenue comparison.
- **Statistics:** Descriptive rates and intervals where meaningful; explain censoring and that historical association is not causal.
- **Interpretation/recommendations:** Distinguish customer churn from revenue change and plan mix; pending actual results.
- **Status/findings:** Pending.

## Module 5: A/B Testing and Statistical Validation

- **Business objective:** Check experiment allocation and estimate paid-conversion differences.
- **Questions:** Are users evenly distributed between A and B? Which variant has higher paid conversion? Is the conversion difference statistically significant?
- **Tables:** `experiment_assignment`, `users`, `subscriptions` and/or `payments` according to a predeclared paid-conversion definition.
- **SQL:** Confirm assignment grain and variant counts; construct one outcome per assigned user with an intent-to-treat denominator.
- **Python:** Validate data shape and missingness; perform sample-ratio-mismatch check, two-proportion inference, and confidence interval calculation using SciPy or an explicitly documented method.
- **Visualisations:** Variant conversion with confidence intervals.
- **Statistics:** State null/alternative hypotheses, alpha, test, interval method, and assumptions. Statistical significance alone does not establish product impact.
- **Interpretation/recommendations:** Make a recommendation only after data validity and results are reviewed; pending actual results.
- **Status/findings:** Pending. The current CSV header is `experiment`, not `experiment_name`; use the actual field unless a separately verified database schema says otherwise.

## Module 6: Synthetic Marketing Performance

- **Business objective:** Demonstrate campaign metric calculations on explicitly simulated data and a synthetic single-touch user mapping.
- **Questions:** Which campaigns generate more clicks and signups? What are CPC, CTR, and signup conversion? Which campaigns generate higher 30-day revenue and ROAS? What is estimated CAC for paying customers?
- **Tables:** `marketing_campaigns`, `campaign_performance_daily`, `user_campaign_attribution`, `synthetic_marketing_assumptions`, plus `users` and `payments` for 30-day revenue.
- **SQL:** Aggregate daily metrics; calculate CTR = clicks / impressions, CPC = spend / clicks, signup conversion = attributed signups / clicks, 30-day revenue, ROAS = revenue / spend, and CAC = spend / distinct 30-day payers. Use `NULLIF` for zero denominators and document eligible cohorts.
- **Python:** Reconcile daily signup totals to assigned users and validate numerator/denominator windows.
- **Visualisations:** Campaign performance, cost/conversion, and ROAS charts.
- **Statistics:** Descriptive only unless an explicit simulation design supports a valid inferential procedure.
- **Interpretation/recommendations:** Label all generated impressions, clicks, spend, campaign assignments, and derived results synthetic; recommendations are exercise outputs, not advertising advice based on observed platform data.
- **Status/findings:** Pending.

## Deliverable checklist per module

- [ ] SQL query saved under `sql/` or linked to the preserved root SQL file.
- [ ] Python analysis saved under the existing root workflow or `notebooks/` without breaking data paths.
- [ ] Each chart generated from validated query outputs under `outputs/figures/`.
- [ ] Definitions, denominators, limitations, and result validation recorded in `docs/METHODOLOGY.md`.
- [ ] Findings and recommendations added here and to `README.md` only after analysis.
- [ ] Progress checklist updated.
