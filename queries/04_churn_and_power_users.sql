-- ============================================================
-- 04. Active vs. Churned Subscriber Engagement
-- Goal: Compare listening habits between Free, Active Paid, and Churned Paid users
-- ============================================================

-- 4.1 Engagement profile by subscriber segment
WITH user_latest_sub AS (
    SELECT
        s.user_id,
        p.plan_name,
        p.monthly_price,
        s.status
    FROM subscriptions s
    INNER JOIN plans p ON s.plan_id = p.plan_id
    WHERE s.subscription_id = (
        SELECT MAX(s2.subscription_id)
        FROM subscriptions s2
        WHERE s2.user_id = s.user_id
    )
),
user_stats AS (
    SELECT
        u.user_id,
        CASE
            WHEN uls.monthly_price IS NULL OR uls.monthly_price = 0 THEN 'Free Tier'
            WHEN uls.status = 'active' THEN 'Active Paid'
            ELSE 'Churned Paid'
        END AS user_segment,
        COUNT(ls.session_id) AS total_streams,
        COALESCE(SUM(ls.seconds_played) / 60.0, 0) AS total_minutes,
        COALESCE(AVG(ls.completed_track), 0) AS completion_rate
    FROM users u
    LEFT JOIN user_latest_sub uls ON u.user_id = uls.user_id
    LEFT JOIN listening_sessions ls ON u.user_id = ls.user_id
    GROUP BY u.user_id, user_segment
)
SELECT
    user_segment,
    COUNT(user_id) AS users,
    ROUND(AVG(total_streams), 1) AS avg_streams_per_user,
    ROUND(AVG(total_minutes), 1) AS avg_minutes_per_user,
    ROUND(100.0 * AVG(completion_rate), 2) AS avg_completion_pct
FROM user_stats
GROUP BY user_segment
ORDER BY avg_minutes_per_user DESC;

-- 4.2 Top 10 power listeners (engagement leaderboard)
SELECT
    u.user_id,
    u.country,
    u.acquisition_channel,
    COUNT(ls.session_id) AS total_streams,
    ROUND(SUM(ls.seconds_played) / 60.0, 1) AS total_minutes_listened
FROM users u
INNER JOIN listening_sessions ls ON u.user_id = ls.user_id
GROUP BY u.user_id, u.country, u.acquisition_channel
ORDER BY total_minutes_listened DESC
LIMIT 10;
