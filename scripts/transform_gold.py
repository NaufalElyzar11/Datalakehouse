import duckdb

con = duckdb.connect("mlbb.duckdb")

# ===============================
# GOLD 1: SUMMARY (MACRO / DAY)
# ===============================
con.execute("""
CREATE OR REPLACE TABLE gold_summary AS
SELECT
    CASE
        WHEN academic_calendar.is_school_day THEN 'School Day'
        ELSE 'Non School Day'
    END AS day_type,
    COUNT(*) AS total_match,
    SUM(match_result = 'Victory') AS total_win,
    ROUND(SUM(match_result = 'Victory') * 100.0 / COUNT(*), 2) AS winrate,
    ROUND(AVG(match_duration_min), 2) AS avg_duration_min
FROM silver_matches
JOIN academic_calendar
    ON DATE(match_start_time) = academic_calendar.date
GROUP BY 1;
""")

# ===============================
# GOLD 2: CONFIDENCE
# ===============================
con.execute("""
CREATE OR REPLACE TABLE gold_confidence AS
SELECT
    day_type,
    total_match,
    winrate,
    CASE
        WHEN total_match >= 30 THEN 'HIGH'
        WHEN total_match >= 15 THEN 'MEDIUM'
        ELSE 'LOW'
    END AS confidence_level
FROM gold_summary;
""")

# ===============================
# GOLD 3: RECOMMENDATION (MACRO)
# ===============================
con.execute("""
CREATE OR REPLACE TABLE gold_recommendation AS
SELECT
    day_type,
    winrate,
    confidence_level,
    CASE
        WHEN winrate >= 55 AND confidence_level = 'HIGH'
            THEN 'SANGAT DISARANKAN PUSH RANK'
        WHEN winrate >= 50
            THEN 'BOLEH PUSH RANK'
        ELSE 'SEBAIKNYA HINDARI PUSH RANK'
    END AS recommendation
FROM gold_confidence
ORDER BY winrate DESC;
""")

# ===============================
# GOLD 4: TIME SLOT RECOMMENDATION (MICRO)
# ===============================
con.execute("""
CREATE OR REPLACE TABLE gold_time_recommendation AS
SELECT
    play_time_slot,
    CASE
        WHEN academic_calendar.is_school_day THEN 'School Day'
        ELSE 'Non School Day'
    END AS day_type,
    COUNT(*) AS total_match,
    ROUND(
        SUM(CASE WHEN match_result = 'Victory' THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*),
        2
    ) AS winrate,
    CASE
        WHEN COUNT(*) >= 2
             AND SUM(CASE WHEN match_result = 'Victory' THEN 1 ELSE 0 END)
                 * 100.0 / COUNT(*) >= 55
            THEN 'DISARANKAN PUSH RANK'
        WHEN COUNT(*) = 1
            THEN 'DATA TERBATAS'
        ELSE 'SEBAIKNYA HINDARI PUSH RANK'
    END AS recommendation
FROM silver_matches
JOIN academic_calendar
    ON DATE(match_start_time) = academic_calendar.date
GROUP BY play_time_slot, day_type
ORDER BY winrate DESC;
""")

print("Gold layer FINAL created (baseline prescriptive)")
