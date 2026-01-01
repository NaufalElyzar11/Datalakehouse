import subprocess
import sys

def run(cmd, title):
    print(f"\n {title}")
    result = subprocess.run(cmd, shell=True)
    if result.returncode != 0:
        print(f"Gagal di step: {title}")
        sys.exit(1)

# INFRA
run("docker compose up -d", "Menyalakan MinIO")

# INGEST
run("python scripts/ingest_sheets.py", "Ingest Google Sheets")
run("python scripts/ingest_academic_sql.py", "Generate Academic Calendar")
run("python scripts/ingest_holidays_api.py", "Ingest Holiday API")
run("python scripts/ingest_weather_api.py", "Ingest Weather API")

# TRANSFORM
run("python scripts/transform_silver.py", "Transform Bronze → Silver")
run("python scripts/transform_gold.py", "Transform Silver → Gold")

# GOVERNANCE 
run("python scripts/quality_check.py", "Data Quality Check")
run("python scripts/publish_parquet.py", "Publish Parquet to Data Lake")
run("python scripts/publish_metadata.py", "Publish Metadata to Data Lake")

print("\n PIPELINE DATA LAKEHOUSE SELESAI")

# PRESENTATION
print("\nMenjalankan Dashboard")
run("python -m streamlit run app/streamlit_app.py", "Streamlit Dashboard")
