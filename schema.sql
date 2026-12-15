-- PulseStream Music Streaming Database Schema
-- Dialect: SQLite (ANSI SQL compatible)

DROP TABLE IF EXISTS listening_sessions;
DROP TABLE IF EXISTS subscriptions;
DROP TABLE IF EXISTS tracks;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS plans;

CREATE TABLE plans (
    plan_id INTEGER PRIMARY KEY,
    plan_name TEXT NOT NULL,
    monthly_price REAL NOT NULL,
    ad_supported INTEGER NOT NULL CHECK (ad_supported IN (0, 1))
);

CREATE TABLE users (
    user_id INTEGER PRIMARY KEY,
    signup_date DATE NOT NULL,
    country TEXT NOT NULL,
    acquisition_channel TEXT NOT NULL,
    age_group TEXT NOT NULL
);

CREATE TABLE subscriptions (
    subscription_id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    plan_id INTEGER NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    status TEXT NOT NULL CHECK (status IN ('active', 'churned')),
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (plan_id) REFERENCES plans(plan_id)
);

CREATE TABLE tracks (
    track_id INTEGER PRIMARY KEY,
    track_title TEXT NOT NULL,
    artist_name TEXT NOT NULL,
    genre TEXT NOT NULL,
    duration_sec INTEGER NOT NULL
);

CREATE TABLE listening_sessions (
    session_id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    track_id INTEGER NOT NULL,
    session_timestamp TIMESTAMP NOT NULL,
    seconds_played INTEGER NOT NULL,
    device_type TEXT NOT NULL,
    completed_track INTEGER NOT NULL CHECK (completed_track IN (0, 1)),
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (track_id) REFERENCES tracks(track_id)
);

CREATE INDEX idx_subs_user_id ON subscriptions(user_id);
CREATE INDEX idx_sessions_user_id ON listening_sessions(user_id);
CREATE INDEX idx_sessions_ts ON listening_sessions(session_timestamp);
