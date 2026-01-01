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

# CREATE BUCKETS IF NOT EXISTS
con.execute("CREATE SCHEMA IF NOT EXISTS silver;")
con.execute("CREATE SCHEMA IF NOT EXISTS gold;")

# DuckDB uses S3 path directly → ensure bucket via dummy write
con.execute("""
COPY (
    SELECT 1 AS dummy
)
TO 's3://silver/.init'
(FORMAT CSV);
""")

con.execute("""
COPY (
    SELECT 1 AS dummy
)
TO 's3://gold/.init'
(FORMAT CSV);
""")

# EXPORT PARQUET
con.execute("""
COPY silver_matches
TO 's3://silver/mlbb/silver_matches.parquet'
(FORMAT PARQUET);
""")

con.execute("""
COPY gold_time_recommendation
TO 's3://gold/mlbb/gold_time_recommendation.parquet'
(FORMAT PARQUET);
""")

print("Parquet successfully published to MinIO")
