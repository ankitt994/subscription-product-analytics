--Let's understand where users are coming from
SELECT
    acquisition_channel,
    COUNT(*) AS total_signups
FROM users
GROUP BY acquisition_channel
ORDER BY total_signups DESC;

-- let's check the device distribution of our 40,000 users.
SELECT
    device,
    COUNT(*) AS total_signups
FROM users
GROUP BY device
ORDER BY total_signups DESC;

-- Let's understand the geographical distribution of users, including the missing country values.
SELECT
    country,
    COUNT(*) AS total_users
FROM users
GROUP BY country
ORDER BY total_users DESC;

--Check acquisition channels against devices
SELECT * FROM events  SELECT * FROM users

SELECT
    acquisition_channel,
    device,
    COUNT(*) AS total_signups
FROM users
GROUP BY acquisition_channel, device
ORDER BY acquisition_channel, total_signups DESC;

--Check signup trends over time
-- We want to understand how the user base grew month by month.
WITH monthly_growth AS(SELECT DATE_TRUNC('Month', signup_date)::DATE AS months, COUNT(*) AS total_users
FROM users
GROUP BY months),
MOM as(SELECT months, LAG(total_users) OVER(ORDER BY months) AS previous_month,total_users
FROM monthly_growth)

SELECT months, previous_month,total_users,total_users-previous_month AS signup_growth,ROUND(
    (total_users - previous_month) * 100.0
    / NULLIF(previous_month, 0),
    2
) AS mom_growth_pct
FROM mom