-- Corrected versions of the existing SQL queries.
-- This file contains read-only SELECT statements and does not change database objects or data.

-- 1. Check orphan user IDs across related tables.
SELECT 'subscriptions' AS table_name, COUNT(*) AS orphan_records
FROM subscriptions s
LEFT JOIN users u ON s.user_id = u.user_id
WHERE u.user_id IS NULL

UNION ALL

SELECT 'events' AS table_name, COUNT(*) AS orphan_records
FROM events e
LEFT JOIN users u ON e.user_id = u.user_id
WHERE u.user_id IS NULL

UNION ALL

SELECT 'payments' AS table_name, COUNT(*) AS orphan_records
FROM payments p
LEFT JOIN users u ON p.user_id = u.user_id
WHERE u.user_id IS NULL

UNION ALL

SELECT 'experiment_assignment' AS table_name, COUNT(*) AS orphan_records
FROM experiment_assignment ea
LEFT JOIN users u ON ea.user_id = u.user_id
WHERE u.user_id IS NULL;

-- 2. Check NULL values in users.
SELECT
    COUNT(*) FILTER (WHERE signup_date IS NULL) AS null_signup_date,
    COUNT(*) FILTER (WHERE acquisition_channel IS NULL) AS null_channel,
    COUNT(*) FILTER (WHERE country IS NULL) AS null_country,
    COUNT(*) FILTER (WHERE device IS NULL) AS null_device,
    COUNT(*) FILTER (WHERE pre_engagement_7d IS NULL) AS null_engagement
FROM users;

-- 3. Check NULL values in subscriptions.
SELECT
    COUNT(*) FILTER (WHERE user_id IS NULL) AS null_user_id,
    COUNT(*) FILTER (WHERE plan IS NULL) AS null_plan,
    COUNT(*) FILTER (WHERE monthly_price IS NULL) AS null_price,
    COUNT(*) FILTER (WHERE trial_start_date IS NULL) AS null_trial_date,
    COUNT(*) FILTER (WHERE paid_start_date IS NULL) AS null_paid_date,
    COUNT(*) FILTER (WHERE end_date IS NULL) AS null_end_date,
    COUNT(*) FILTER (WHERE status IS NULL) AS null_status
FROM subscriptions;

-- 4. Check NULL values in payments.
SELECT
    COUNT(*) FILTER (WHERE payment_id IS NULL) AS null_payment_id,
    COUNT(*) FILTER (WHERE user_id IS NULL) AS null_user_id,
    COUNT(*) FILTER (WHERE payment_date IS NULL) AS null_payment_date,
    COUNT(*) FILTER (WHERE amount IS NULL) AS null_amount
FROM payments;

-- 5. Check NULL values in events.
SELECT
    COUNT(*) FILTER (WHERE event_id IS NULL) AS null_event_id,
    COUNT(*) FILTER (WHERE user_id IS NULL) AS null_user_id,
    COUNT(*) FILTER (WHERE event_date IS NULL) AS null_event_date,
    COUNT(*) FILTER (WHERE event_type IS NULL) AS null_event_type
FROM events;

-- 6. Check NULL values in experiment assignments.
SELECT
    COUNT(*) FILTER (WHERE user_id IS NULL) AS null_user_id,
    COUNT(*) FILTER (WHERE experiment_name IS NULL) AS null_experiment_name,
    COUNT(*) FILTER (WHERE variant IS NULL) AS null_variant,
    COUNT(*) FILTER (WHERE assignment_date IS NULL) AS null_assignment_date
FROM experiment_assignment;

-- 7. Count subscriptions by status.
SELECT
    status,
    COUNT(*) AS total_records
FROM subscriptions
GROUP BY status
ORDER BY total_records DESC;

-- 8. Count subscriptions by plan.
SELECT
    plan,
    COUNT(*) AS total_subscriptions
FROM subscriptions
GROUP BY plan
ORDER BY total_subscriptions DESC;

-- 9. Count subscriptions by plan and monthly price.
SELECT
    plan,
    monthly_price,
    COUNT(*) AS total_subscriptions
FROM subscriptions
GROUP BY plan, monthly_price
ORDER BY plan, monthly_price;

-- 10. Count events and unique users by event type.
SELECT
    event_type,
    COUNT(*) AS total_events,
    COUNT(DISTINCT user_id) AS unique_users
FROM events
GROUP BY event_type
ORDER BY total_events DESC;

-- 11. Count signups by acquisition channel.
SELECT
    acquisition_channel,
    COUNT(*) AS total_signups
FROM users
GROUP BY acquisition_channel
ORDER BY total_signups DESC;

-- 12. Count signups by device.
SELECT
    device,
    COUNT(*) AS total_signups
FROM users
GROUP BY device
ORDER BY total_signups DESC;

-- 13. Count users by country, including NULL country values.
SELECT
    country,
    COUNT(*) AS total_users
FROM users
GROUP BY country
ORDER BY total_users DESC;

-- 14. Inspect events and users.
SELECT * FROM events;
SELECT * FROM users;

-- 15. Count signups by acquisition channel and device.
SELECT
    acquisition_channel,
    device,
    COUNT(*) AS total_signups
FROM users
GROUP BY acquisition_channel, device
ORDER BY acquisition_channel, total_signups DESC;

-- 16. Calculate month-over-month signup counts and growth.
WITH monthly_growth AS (
    SELECT
        DATE_TRUNC('month', signup_date)::date AS months,
        COUNT(*) AS total_users
    FROM users
    GROUP BY DATE_TRUNC('month', signup_date)::date
),
mom AS (
    SELECT
        months,
        LAG(total_users) OVER (ORDER BY months) AS previous_month,
        total_users
    FROM monthly_growth
)
SELECT
    months,
    previous_month,
    total_users,
    total_users - previous_month AS signup_growth,
    ROUND(
        (total_users - previous_month) * 100.0
        / NULLIF(previous_month, 0),
        2
    ) AS mom_growth_pct
FROM mom
ORDER BY months;
