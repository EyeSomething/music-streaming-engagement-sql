-- ============================================================
-- 02. Free-to-Paid Conversion Analysis
-- Goal: Measure conversion rates and days-to-convert by channel & age group
-- ============================================================

-- 2.1 Paid conversion rate and average days to convert by acquisition channel
WITH paid_conversions AS (
    SELECT
        s.user_id,
        MIN(s.start_date) AS first_paid_date
    FROM subscriptions s
    INNER JOIN plans p ON s.plan_id = p.plan_id
    WHERE p.monthly_price > 0
    GROUP BY s.user_id
)
SELECT
    u.acquisition_channel,
    COUNT(u.user_id) AS total_users,
    COUNT(pc.user_id) AS paid_users,
    ROUND(100.0 * COUNT(pc.user_id) / COUNT(u.user_id), 2) AS paid_conversion_pct,
    ROUND(
        AVG(JULIANDAY(pc.first_paid_date) - JULIANDAY(u.signup_date)),
        1
    ) AS avg_days_to_convert
FROM users u
LEFT JOIN paid_conversions pc ON u.user_id = pc.user_id
GROUP BY u.acquisition_channel
ORDER BY paid_conversion_pct DESC;

-- 2.2 Paid conversion rate by age group
WITH paid_users AS (
    SELECT DISTINCT s.user_id
    FROM subscriptions s
    INNER JOIN plans p ON s.plan_id = p.plan_id
    WHERE p.monthly_price > 0
)
SELECT
    u.age_group,
    COUNT(u.user_id) AS total_users,
    COUNT(pu.user_id) AS paid_users,
    ROUND(100.0 * COUNT(pu.user_id) / COUNT(u.user_id), 2) AS paid_conversion_pct
FROM users u
LEFT JOIN paid_users pu ON u.user_id = pu.user_id
GROUP BY u.age_group
ORDER BY paid_conversion_pct DESC;
