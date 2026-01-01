import duckdb

con = duckdb.connect("mlbb.duckdb")

con.execute("""
CREATE OR REPLACE TABLE academic_calendar AS
SELECT
    d::DATE AS date,
    CASE
        WHEN strftime('%w', d) BETWEEN '1' AND '5' THEN TRUE
        ELSE FALSE
    END AS is_school_day
FROM generate_series(
    DATE '2023-01-01',
    DATE '2024-12-31',
    INTERVAL 1 DAY
) t(d);
""")

print("Academic calendar (2023–2024) generated")
