-- ============================================================
-- 01. Data Exploration & User Base Overview
-- Goal: Inspect table sizes, plan distribution, and signup volume
-- ============================================================

-- 1.1 Row counts across all tables
SELECT 'plans' AS table_name, COUNT(*) AS row_count FROM plans
UNION ALL
SELECT 'users', COUNT(*) FROM users
UNION ALL
SELECT 'subscriptions', COUNT(*) FROM subscriptions
UNION ALL
SELECT 'tracks', COUNT(*) FROM tracks
UNION ALL
SELECT 'listening_sessions', COUNT(*) FROM listening_sessions;

-- 1.2 Current subscription status breakdown by plan
SELECT
    p.plan_name,
    p.monthly_price,
    COUNT(s.subscription_id) AS total_subscriptions,
    SUM(CASE WHEN s.status = 'active' THEN 1 ELSE 0 END) AS active_subs,
    SUM(CASE WHEN s.status = 'churned' THEN 1 ELSE 0 END) AS churned_subs,
    ROUND(
        100.0 * SUM(CASE WHEN s.status = 'churned' THEN 1 ELSE 0 END) / COUNT(s.subscription_id),
        2
    ) AS churn_rate_pct
FROM plans p
LEFT JOIN subscriptions s ON p.plan_id = s.plan_id
GROUP BY p.plan_id, p.plan_name, p.monthly_price
ORDER BY p.monthly_price;

-- 1.3 Users with zero listening sessions (dormant signups via LEFT JOIN anti-join)
SELECT
    u.acquisition_channel,
    COUNT(u.user_id) AS dormant_users
FROM users u
LEFT JOIN listening_sessions ls ON u.user_id = ls.user_id
WHERE ls.session_id IS NULL
GROUP BY u.acquisition_channel
ORDER BY dormant_users DESC;
