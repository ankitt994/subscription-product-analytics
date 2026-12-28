-- Adds the four synthetic marketing tables and leaves the original five tables untouched.
-- Run this file in pgAdmin's Query Tool while connected to subscription_product_analytics.
-- Then import the matching CSV into each table using pgAdmin's Import/Export Data dialog.

CREATE TABLE marketing_campaigns (
    campaign_id TEXT PRIMARY KEY,
    campaign_name TEXT NOT NULL,
    acquisition_channel TEXT NOT NULL,
    platform TEXT NOT NULL,
    campaign_objective TEXT NOT NULL,
    campaign_start_date DATE NOT NULL,
    campaign_end_date DATE NOT NULL,
    currency TEXT NOT NULL,
    data_origin TEXT NOT NULL
);

CREATE TABLE campaign_performance_daily (
    campaign_id TEXT NOT NULL REFERENCES marketing_campaigns (campaign_id),
    report_date DATE NOT NULL,
    impressions BIGINT NOT NULL,
    clicks BIGINT NOT NULL,
    spend_usd NUMERIC(12, 2) NOT NULL,
    attributed_signups BIGINT NOT NULL,
    data_origin TEXT NOT NULL,
    PRIMARY KEY (campaign_id, report_date)
);

CREATE TABLE user_campaign_attribution (
    user_id INTEGER PRIMARY KEY REFERENCES users (user_id),
    acquisition_channel TEXT NOT NULL,
    campaign_id TEXT REFERENCES marketing_campaigns (campaign_id),
    attribution_date DATE NOT NULL,
    attribution_method TEXT NOT NULL,
    attribution_status TEXT NOT NULL,
    revenue_eligible_30d BOOLEAN NOT NULL,
    revenue_window_days INTEGER NOT NULL
);

CREATE TABLE synthetic_marketing_assumptions (
    acquisition_channel TEXT PRIMARY KEY,
    platform TEXT NOT NULL,
    assumed_target_ctr NUMERIC NOT NULL,
    assumed_click_to_signup_rate NUMERIC NOT NULL,
    assumed_cpc_usd NUMERIC NOT NULL,
    assumption_note TEXT NOT NULL
);
