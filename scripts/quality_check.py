import duckdb
import os

os.makedirs("metadata", exist_ok=True)

con = duckdb.connect("mlbb.duckdb")

df = con.execute("""
SELECT
    COUNT(*) AS total_rows,
    COUNT(match_duration_min) AS valid_duration,
    COUNT(*) - COUNT(match_duration_min) AS invalid_duration,
    SUM(match_duration_min < 5 OR match_duration_min > 60) AS duration_outlier
FROM silver_matches;
""").fetchdf()

df.to_csv("metadata/silver_matches_quality_report.csv", index=False)
print("Data quality report generated")
