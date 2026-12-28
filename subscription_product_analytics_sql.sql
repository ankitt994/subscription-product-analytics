-- Check orphan user IDs
-- We need to verify that every user_id in the other four tables exists in the users table.
SELECT 'subscriptions' AS table_name, COUNT(*) AS orphan_records
FROM subscriptions s
LEFT JOIN users u ON s.user_id = u.user_id
WHERE u.user_id IS NULL

UNION ALL

SELECT 'events', COUNT(*)
FROM events e
LEFT JOIN users u ON e.user_id = u.user_id
WHERE u.user_id IS NULL

UNION ALL

SELECT 'payments', COUNT(*)
FROM payments p
LEFT JOIN users u ON p.user_id = u.user_id
WHERE u.user_id IS NULL

UNION ALL

SELECT 'experiment_assignment', COUNT(*)
FROM experiment_assignment ea
LEFT JOIN users u ON ea.user_id = u.user_id
WHERE u.user_id IS NULL;

-- Check NULL values
-- Let's start with the users table. (1,134 out of 40,000 users = 2.835%.)

SELECT
    COUNT(*) FILTER (WHERE signup_date IS NULL) AS null_signup_date,
    COUNT(*) FILTER (WHERE acquisition_channel IS NULL) AS null_channel,
    COUNT(*) FILTER (WHERE country IS NULL) AS null_country,
    COUNT(*) FILTER (WHERE device IS NULL) AS null_device,
    COUNT(*) FILTER (WHERE pre_engagement_7d IS NULL) AS null_engagement
FROM users;

--NULLs in subscriptions
SELECT
    COUNT(*) FILTER (WHERE user_id IS NULL) AS null_user_id,
    COUNT(*) FILTER (WHERE plan IS NULL) AS null_plan,
    COUNT(*) FILTER (WHERE monthly_price IS NULL) AS null_price,
    COUNT(*) FILTER (WHERE trial_start_date IS NULL) AS null_trial_date,
    COUNT(*) FILTER (WHERE paid_start_date IS NULL) AS null_paid_date,
    COUNT(*) FILTER (WHERE end_date IS NULL) AS null_end_date,
    COUNT(*) FILTER (WHERE status IS NULL) AS null_status
FROM subscriptions;

--NULLs in payments
SELECT
    COUNT(*) FILTER (WHERE payment_id IS NULL) AS null_payment_id,
    COUNT(*) FILTER (WHERE user_id IS NULL) AS null_user_id,
    COUNT(*) FILTER (WHERE payment_date IS NULL) AS null_payment_date,
    COUNT(*) FILTER (WHERE amount IS NULL) AS null_amount
FROM payments;

-- NULL values in events
SELECT
    COUNT(*) FILTER (WHERE event_id IS NULL) AS null_event_id,
    COUNT(*) FILTER (WHERE user_id IS NULL) AS null_user_id,
    COUNT(*) FILTER (WHERE event_date IS NULL) AS null_event_date,
    COUNT(*) FILTER (WHERE event_type IS NULL) AS null_event_type
FROM events;

-- experiment_assignment NULL check
SELECT
    COUNT(*) FILTER (WHERE user_id IS NULL) AS null_user_id,
    COUNT(*) FILTER (WHERE experiment_name IS NULL) AS null_experiment_name,
    COUNT(*) FILTER (WHERE variant IS NULL) AS null_variant,
    COUNT(*) FILTER (WHERE assignment_date IS NULL) AS null_assignment_date
FROM experiment_assignment;

--Churn and active subscribers
SELECT
    status,
    COUNT(*) AS total_records
FROM subscriptions
GROUP BY status
ORDER BY total_records DESC;

--Plan Types
SELECT
    plan,
    COUNT(*) AS total_subscriptions
FROM 
GROUP BY plan
ORDER BY total_subscriptions DESC;

-- Check the monthly price associated with each plan.
SELECT
    plan,
    monthly_price,
    COUNT(*) AS total_subscriptions
FROM subscriptions
GROUP BY plan, monthly_price
ORDER BY plan, monthly_price;

--Let's check the events table. We need to understand what users actually do inside the product.
SELECT
    event_type,
    COUNT(*) AS total_events,
    COUNT(DISTINCT user_id) AS unique_users
FROM events
GROUP BY event_type
ORDER BY total_events DESC;

--Let's understand where users are coming from
SELECT
    acquisition_channel,
    COUNT(*) AS total_signups
FROM users
GROUP BY acquisition_channel
ORDER BY total_signups DESC;