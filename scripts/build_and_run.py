"""Build the PulseStream SQLite database, execute SQL queries, and generate SVG visuals."""

from __future__ import annotations

import csv
import datetime as dt
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CSV_DIR = DATA_DIR / "csv"
DB_PATH = DATA_DIR / "music_streaming.db"
QUERIES_DIR = ROOT / "queries"
RESULTS_DIR = ROOT / "results"
VISUALS_DIR = ROOT / "visuals"


def ensure_dirs() -> None:
    for d in (DATA_DIR, CSV_DIR, RESULTS_DIR, VISUALS_DIR):
        d.mkdir(parents=True, exist_ok=True)


def generate_data():
    rng = random.Random(108)

    plans = [
        (1, "Free", 0.00, 1),
        (2, "Student", 5.99, 0),
        (3, "Individual", 10.99, 0),
        (4, "Family", 16.99, 0),
    ]

    tracks = [
        (1, "Midnight Neon", "Luna Park", "Pop", 204),
        (2, "Golden Hour Drive", "The Coastlines", "Indie", 228),
        (3, "Concrete Echoes", "Vex & Tone", "Hip-Hop", 195),
        (4, "Velvet Horizon", "Mina Sol", "R&B", 216),
        (5, "Pulse Runner", "Kairo", "Electronic", 242),
        (6, "Quiet Rain", "Nordic Felt", "Lo-Fi", 174),
        (7, "Electric Avenue 99", "Sora", "Pop", 198),
        (8, "Paper Boats", "Hollow Pines", "Indie", 235),
        (9, "Crown Heavy", "Dante Blu", "Hip-Hop", 188),
        (10, "Afterglow", "Sable", "R&B", 221),
        (11, "Submerged", "Analog Drift", "Electronic", 260),
        (12, "Study Lamp", "Bento Beats", "Lo-Fi", 162),
        (13, "Wildfire Heart", "Red Canyon", "Rock", 238),
        (14, "Silver Strings", "Clara Vance", "Rock", 249),
        (15, "Starlight Club", "Nova Ray", "Pop", 205),
        (16, "Late Train Home", "Bento Beats", "Lo-Fi", 180),
        (17, "Bassline Therapy", "Kairo", "Electronic", 215),
        (18, "City Lights", "Vex & Tone", "Hip-Hop", 202),
    ]

    channels = ["Referral", "Organic Search", "App Store", "Paid Social", "Influencer"]
    channel_weights = [16, 26, 20, 26, 12]
    channel_conv_prob = {
        "Referral": 0.47,
        "Organic Search": 0.35,
        "App Store": 0.29,
        "Influencer": 0.25,
        "Paid Social": 0.18,
    }
    countries = ["US", "UK", "Canada", "Germany", "Australia"]
    country_weights = [46, 18, 14, 12, 10]
    age_groups = ["18-24", "25-34", "35-44", "45+"]
    age_weights = [30, 36, 21, 13]

    devices = ["Mobile", "Desktop", "Smart Speaker", "Tablet"]
    device_weights = [66, 19, 10, 5]

    users = []
    subscriptions = []
    sessions = []
    sub_id = 1
    session_id = 1

    start_year = dt.date(2025, 1, 1)
    end_year = dt.date(2025, 12, 31)

    for user_id in range(1, 2501):
        signup_offset = rng.randint(0, 330)
        signup_date = start_year + dt.timedelta(days=signup_offset)
        country = rng.choices(countries, weights=country_weights, k=1)[0]
        channel = rng.choices(channels, weights=channel_weights, k=1)[0]
        age = rng.choices(age_groups, weights=age_weights, k=1)[0]
        users.append((user_id, signup_date.isoformat(), country, channel, age))

        # Every user starts on Free plan
        conv_prob = channel_conv_prob[channel]
        if age == "25-34":
            conv_prob += 0.06
        elif age == "18-24":
            conv_prob -= 0.03

        converted = rng.random() < conv_prob
        if not converted:
            subscriptions.append((sub_id, user_id, 1, signup_date.isoformat(), None, "active"))
            sub_id += 1
            segment = "free"
            active_until = end_year
        else:
            days_to_conv = rng.randint(3, 45)
            conv_date = min(end_year - dt.timedelta(days=5), signup_date + dt.timedelta(days=days_to_conv))
            subscriptions.append((sub_id, user_id, 1, signup_date.isoformat(), conv_date.isoformat(), "churned"))
            sub_id += 1

            if age == "18-24":
                paid_plan = rng.choices([2, 3, 4], weights=[55, 38, 7], k=1)[0]
            elif age in ("35-44", "45+"):
                paid_plan = rng.choices([3, 4], weights=[55, 45], k=1)[0]
            else:
                paid_plan = rng.choices([2, 3, 4], weights=[10, 68, 22], k=1)[0]

            churn_prob = 0.24 if paid_plan == 3 else (0.16 if paid_plan == 4 else 0.28)
            if rng.random() < churn_prob and (end_year - conv_date).days > 40:
                churn_days = rng.randint(30, max(31, (end_year - conv_date).days - 10))
                churn_date = conv_date + dt.timedelta(days=churn_days)
                subscriptions.append((sub_id, user_id, paid_plan, conv_date.isoformat(), churn_date.isoformat(), "churned"))
                sub_id += 1
                segment = "churned_paid"
                active_until = churn_date
            else:
                subscriptions.append((sub_id, user_id, paid_plan, conv_date.isoformat(), None, "active"))
                sub_id += 1
                segment = "active_paid"
                active_until = end_year

        # 4% of free users are dormant (0 listening sessions)
        if segment == "free" and rng.random() < 0.045:
            continue

        # Generate listening sessions
        if segment == "active_paid":
            n_sessions = rng.randint(18, 42)
            comp_base = 0.84
        elif segment == "churned_paid":
            n_sessions = rng.randint(8, 20)
            comp_base = 0.68
        else:
            n_sessions = rng.randint(5, 18)
            comp_base = 0.62

        span_days = max(1, (active_until - signup_date).days)
        for _ in range(n_sessions):
            s_day = signup_date + dt.timedelta(days=rng.randint(0, span_days))
            s_hour = rng.randint(7, 23)
            s_min = rng.randint(0, 59)
            s_ts = f"{s_day.isoformat()} {s_hour:02d}:{s_min:02d}:00"
            track = rng.choice(tracks)
            device = rng.choices(devices, weights=device_weights, k=1)[0]

            comp_prob = comp_base + (0.07 if device == "Smart Speaker" else 0.0)
            completed = 1 if rng.random() < min(0.95, comp_prob) else 0
            sec_played = track[4] if completed else rng.randint(25, int(track[4] * 0.72))
            sessions.append((session_id, user_id, track[0], s_ts, sec_played, device, completed))
            session_id += 1

    return plans, users, subscriptions, tracks, sessions


def write_csv(path: Path, headers: list[str], rows: list[tuple]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


def build_database(plans, users, subscriptions, tracks, sessions) -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
    conn.executemany("INSERT INTO plans VALUES (?, ?, ?, ?)", plans)
    conn.executemany("INSERT INTO users VALUES (?, ?, ?, ?, ?)", users)
    conn.executemany("INSERT INTO subscriptions VALUES (?, ?, ?, ?, ?, ?)", subscriptions)
    conn.executemany("INSERT INTO tracks VALUES (?, ?, ?, ?, ?)", tracks)
    conn.executemany("INSERT INTO listening_sessions VALUES (?, ?, ?, ?, ?, ?, ?)", sessions)
    conn.commit()
    conn.close()

    write_csv(CSV_DIR / "plans.csv", ["plan_id", "plan_name", "monthly_price", "ad_supported"], plans)
    write_csv(CSV_DIR / "users.csv", ["user_id", "signup_date", "country", "acquisition_channel", "age_group"], users)
    write_csv(CSV_DIR / "subscriptions.csv", ["subscription_id", "user_id", "plan_id", "start_date", "end_date", "status"], subscriptions)
    write_csv(CSV_DIR / "tracks.csv", ["track_id", "track_title", "artist_name", "genre", "duration_sec"], tracks)
    write_csv(CSV_DIR / "listening_sessions.csv", ["session_id", "user_id", "track_id", "session_timestamp", "seconds_played", "device_type", "completed_track"], sessions)


def split_sql_statements(sql_text: str) -> list[str]:
    statements, buf = [], []
    for line in sql_text.splitlines():
        s = line.strip()
        if not s or s.startswith("--"):
            continue
        buf.append(line)
        if s.endswith(";"):
            statements.append("\n".join(buf))
            buf = []
    if buf:
        statements.append("\n".join(buf))
    return statements


def run_all_queries():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    outputs = {}
    for sql_file in sorted(QUERIES_DIR.glob("*.sql")):
        for idx, stmt in enumerate(split_sql_statements(sql_file.read_text(encoding="utf-8")), start=1):
            cur.execute(stmt)
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            key = f"{sql_file.stem}_q{idx}"
            outputs[key] = (cols, rows)
            write_csv(RESULTS_DIR / f"{key}.csv", cols, rows)
    conn.close()
    return outputs


def make_horizontal_bar_svg(title: str, subtitle: str, labels: list[str], values: list[float], suffix: str, color: str, out_path: Path) -> None:
    width, height = 820, 380
    pad_l, pad_r, pad_t, pad_b = 155, 80, 74, 42
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b
    max_val = max(values) * 1.15

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#0f172a" rx="12"/>',
        f'<text x="36" y="34" fill="#f8fafc" font-family="Segoe UI, Arial, sans-serif" font-size="18" font-weight="700">{title}</text>',
        f'<text x="36" y="54" fill="#94a3b8" font-family="Segoe UI, Arial, sans-serif" font-size="12">{subtitle}</text>',
    ]
    step = plot_h / len(labels)
    bar_h = min(34, step * 0.6)
    for i, (lbl, val) in enumerate(zip(labels, values)):
        y = pad_t + i * step + (step - bar_h) / 2
        w = plot_w * val / max_val
        lines.append(f'<text x="{pad_l - 12}" y="{y + bar_h/2 + 4:.1f}" text-anchor="end" fill="#e2e8f0" font-family="Segoe UI, Arial, sans-serif" font-size="12">{lbl}</text>')
        lines.append(f'<rect x="{pad_l}" y="{y:.1f}" width="{w:.1f}" height="{bar_h:.1f}" rx="5" fill="{color}"/>')
        lines.append(f'<text x="{pad_l + w + 8:.1f}" y="{y + bar_h/2 + 4:.1f}" fill="#f8fafc" font-family="Segoe UI, Arial, sans-serif" font-size="12" font-weight="600">{val:.1f}{suffix}</text>')
    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ensure_dirs()
    data = generate_data()
    build_database(*data)
    outputs = run_all_queries()

    _, conv_rows = outputs["02_conversion_analysis_q1"]
    make_horizontal_bar_svg(
        "Free-to-Paid Conversion Rate by Acquisition Channel",
        "PulseStream — 2,500 Signups in 2025",
        [r[0] for r in conv_rows],
        [float(r[3]) for r in conv_rows],
        "%",
        "#a78bfa",
        VISUALS_DIR / "conversion_by_channel.svg",
    )

    _, seg_rows = outputs["04_churn_and_power_users_q1"]
    make_horizontal_bar_svg(
        "Average Listening Minutes per User by Subscriber Segment",
        "Comparing Active Paid, Churned Paid, and Free Tier users",
        [r[0] for r in seg_rows],
        [float(r[3]) for r in seg_rows],
        " min",
        "#38bdf8",
        VISUALS_DIR / "engagement_by_segment.svg",
    )

    print("Music streaming database, query outputs, and visuals built successfully.")
    for k, (cols, rows) in outputs.items():
        print(f"\n--- {k} ---")
        print(" | ".join(cols))
        for r in rows[:6]:
            print(" | ".join(str(x) for x in r))


if __name__ == "__main__":
    main()
