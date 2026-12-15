-- ============================================================
-- 03. Engagement, MAU & Genre Preferences
-- Goal: Track Monthly Active Users (MAU), device behavior, and top genres
-- ============================================================

-- 3.1 Monthly Active Users (MAU) and average listening minutes per active user
SELECT
    STRFTIME('%Y-%m', session_timestamp) AS activity_month,
    COUNT(DISTINCT user_id) AS monthly_active_users,
    COUNT(session_id) AS total_streams,
    ROUND(SUM(seconds_played) / 60.0, 1) AS total_minutes_played,
    ROUND(
        (SUM(seconds_played) / 60.0) / COUNT(DISTINCT user_id),
        1
    ) AS avg_minutes_per_mau
FROM listening_sessions
GROUP BY activity_month
ORDER BY activity_month;

-- 3.2 Listening engagement by device type
SELECT
    device_type,
    COUNT(session_id) AS total_streams,
    ROUND(
        100.0 * COUNT(session_id) / (SELECT COUNT(*) FROM listening_sessions),
        2
    ) AS stream_share_pct,
    ROUND(AVG(seconds_played), 1) AS avg_seconds_played,
    ROUND(100.0 * AVG(completed_track), 2) AS track_completion_pct
FROM listening_sessions
GROUP BY device_type
ORDER BY total_streams DESC;

-- 3.3 Top genres by total streams and completion rate
SELECT
    t.genre,
    COUNT(ls.session_id) AS total_streams,
    COUNT(DISTINCT ls.user_id) AS unique_listeners,
    ROUND(SUM(ls.seconds_played) / 60.0, 1) AS total_minutes,
    ROUND(100.0 * AVG(ls.completed_track), 2) AS completion_rate_pct
FROM listening_sessions ls
INNER JOIN tracks t ON ls.track_id = t.track_id
GROUP BY t.genre
ORDER BY total_streams DESC;
