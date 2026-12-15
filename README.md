# Music Streaming Engagement & Conversion Analysis (SQL Case Study)

**Level:** Beginner–Intermediate SQL  
**Tools:** SQLite (ANSI SQL), Python (data build & runner)  
**Dataset:** 2,500 users, 3,316 subscription records, and 40,463 listening sessions on **PulseStream** (2025)

---

## Executive Summary

Across **2,500 users** who signed up for **PulseStream** in 2025, **816 (32.64%)** converted from the Free tier to a paid subscription (Student, Individual, or Family), taking an average of **22–24 days** to upgrade.

Conversion performance varies dramatically by acquisition channel: **Referral** converts at **50.00%** (213 of 426 users) — **2.5x higher** than **Paid Social (19.94%)**, which also accounts for the largest share of dormant signups (28 users with zero streams). Engagement strongly separates retained subscribers from churned ones: **Active Paid** users average **96.3 minutes** and an **84.53% track completion rate**, whereas **Churned Paid** users average only **41.1 minutes** and **68.03% completion** — making early listening drop-off a clear leading indicator of churn.

---

## Database Schema (ERD)

```mermaid
erDiagram
    users ||--o{ subscriptions : "holds"
    plans ||--o{ subscriptions : "defines"
    users ||--o{ listening_sessions : "streams"
    tracks ||--o{ listening_sessions : "played_in"

    plans {
        int plan_id PK
        text plan_name
        real monthly_price
        int ad_supported
    }
    users {
        int user_id PK
        date signup_date
        text country
        text acquisition_channel
        text age_group
    }
    subscriptions {
        int subscription_id PK
        int user_id FK
        int plan_id FK
        date start_date
        date end_date
        text status
    }
    tracks {
        int track_id PK
        text track_title
        text artist_name
        text genre
        int duration_sec
    }
    listening_sessions {
        int session_id PK
        int user_id FK
        int track_id FK
        timestamp session_timestamp
        int seconds_played
        text device_type
        int completed_track
    }
```

---

## SQL Skills Demonstrated

- **Common Table Expressions (CTEs)** (`WITH`) to break multi-step conversion and churn logic into readable blocks
- **`LEFT JOIN` anti-joins** (`WHERE ls.session_id IS NULL`) to detect dormant signups with zero streams
- **Correlated subqueries** to isolate each user's latest subscription record
- **Conditional aggregation** (`SUM(CASE WHEN ... THEN 1 ELSE 0 END)`) for plan-level active vs. churned counts
- **Date arithmetic** (`JULIANDAY`) to compute average days-to-convert from signup to first paid plan

---

## Key Findings

### 1. Free-to-Paid Conversion by Acquisition Channel
![Conversion by Channel](visuals/conversion_by_channel.svg)

| Acquisition Channel | Total Users | Paid Users | Conversion Rate | Avg Days to Convert |
|---|---:|---:|---:|---:|
| Referral | 426 | 213 | **50.00%** | 22.7 days |
| Organic Search | 618 | 239 | **38.67%** | 22.1 days |
| App Store | 506 | 153 | **30.24%** | 23.7 days |
| Influencer | 333 | 88 | **26.43%** | 23.1 days |
| Paid Social | 617 | 123 | **19.94%** | 23.9 days |

### 2. Engagement Separates Retained vs. Churned Subscribers
![Engagement by Segment](visuals/engagement_by_segment.svg)

| User Segment | Users | Avg Streams / User | Avg Minutes / User | Avg Completion Rate |
|---|---:|---:|---:|---:|
| Active Paid | 660 | 29.9 | **96.3 min** | **84.53%** |
| Churned Paid | 156 | 14.4 | 41.1 min | 68.03% |
| Free Tier | 1,684 | 11.0 | 30.4 min | 60.34% |

### 3. Plan Retention & Device Behavior
- **Family Plan is stickiest:** Family has the lowest paid churn rate (**14.43%**), compared to Individual (**19.04%**) and Student (**25.32%**).
- **Mobile leads reach; Smart Speakers lead completion:** Mobile drives **65.89%** of all streams, while Smart Speakers achieve the highest track completion rate (**80.23%** vs. ~73% on Mobile/Desktop).

---

## Featured SQL Query

```sql
-- Free-to-paid conversion rate and average days to convert by channel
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
```

---

## Business Recommendations

1. **Double Down on Referral Incentives:** Referrals convert at **50.0%** with the fewest dormant signups (8). Offering a "Give 1 Month, Get 1 Month" referral bonus to Active Paid users is the highest-ROI growth lever.
2. **Audit Paid Social Creative & Onboarding:** Paid Social brings 617 signups but converts at only **19.94%** and generates the most dormant accounts (28). Shift spend toward higher-intent campaigns and trigger an instant onboarding playlist prompt on Day 1.
3. **Trigger Churn-Prevention Nudges When Engagement Drops:** Because Churned Paid users listen less than half as much as Active Paid users (41.1 vs. 96.3 min), flag paid accounts whose track completion falls below 70% or weekly streams drop sharply.
4. **Promote Family Plan Upgrades:** Family plan churn (**14.43%**) is nearly 5 percentage points lower than Individual (**19.04%**). Offer a discounted 2-month Family upgrade trial to Individual subscribers after 60 days.

---

## Repository Structure

```text
music-streaming-engagement-sql/
├── schema.sql
├── data/
│   ├── music_streaming.db
│   └── csv/
├── queries/
│   ├── 01_user_base_overview.sql
│   ├── 02_conversion_analysis.sql
│   ├── 03_engagement_and_genres.sql
│   └── 04_churn_and_power_users.sql
├── results/
├── visuals/
└── scripts/
    └── build_and_run.py
```

## How to Run Locally

```bash
python scripts/build_and_run.py
```
