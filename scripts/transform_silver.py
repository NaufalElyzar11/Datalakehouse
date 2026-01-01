import duckdb

con = duckdb.connect("mlbb.duckdb")

con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute("""
SET s3_endpoint='localhost:9000';
SET s3_access_key_id='minioadmin';
SET s3_secret_access_key='minioadmin';
SET s3_use_ssl=false;
SET s3_url_style='path';
""")

con.execute("""
CREATE OR REPLACE TABLE silver_matches AS
SELECT
    m.battle_id,
    m.player,
    m.match_result,

    -- CLEAN & CLAMP MATCH DURATION (ms → minutes)
    CASE
        WHEN m.match_duration IS NULL THEN NULL
        WHEN NOT regexp_matches(m.match_duration, '^[0-9.]+$') THEN NULL
        WHEN CAST(replace(m.match_duration, '.', '') AS BIGINT)
             BETWEEN 300000 AND 3600000
        THEN CAST(replace(m.match_duration, '.', '') AS BIGINT) / 60000
        ELSE NULL
    END AS match_duration_min,

    m.left_team_kills,
    m.right_team_kills,

    -- Parse match end time from filename
    strptime(
        regexp_extract(m.file, '(\\d{8}-\\d{6})', 1),
        '%Y%m%d-%H%M%S'
    ) AS match_end_time,

    -- Estimate match start time
    CASE
        WHEN CAST(replace(m.match_duration, '.', '') AS BIGINT)
             BETWEEN 300000 AND 3600000
        THEN
            strptime(
                regexp_extract(m.file, '(\\d{8}-\\d{6})', 1),
                '%Y%m%d-%H%M%S'
            )
            - INTERVAL (
                CAST(replace(m.match_duration, '.', '') AS BIGINT) / 1000
            ) SECOND
        ELSE
            strptime(
                regexp_extract(m.file, '(\\d{8}-\\d{6})', 1),
                '%Y%m%d-%H%M%S'
            )
    END AS match_start_time,

    -- WEATHER CONTEXT (JOINED)
    w.rain AS is_rain

FROM read_csv_auto('s3://bronze/mlbb/matches.csv') m
LEFT JOIN read_csv_auto('s3://bronze/weather/weather.csv') w
    ON DATE(
        strptime(
            regexp_extract(m.file, '(\\d{8}-\\d{6})', 1),
            '%Y%m%d-%H%M%S'
        )
    ) = CAST(w.date AS DATE);
""")

con.execute("""
ALTER TABLE silver_matches ADD COLUMN play_time_slot TEXT;
""")

con.execute("""
UPDATE silver_matches
SET play_time_slot =
    CASE
        WHEN EXTRACT(hour FROM match_start_time) BETWEEN 6 AND 10
            THEN 'Pagi (06–11)'
        WHEN EXTRACT(hour FROM match_start_time) BETWEEN 11 AND 14
            THEN 'Siang (11–15)'
        WHEN EXTRACT(hour FROM match_start_time) BETWEEN 15 AND 17
            THEN 'Sore (15–18)'
        ELSE 'Malam (18–24)'
    END;
""")

print("Silver layer FINAL (match + time + weather) created")
