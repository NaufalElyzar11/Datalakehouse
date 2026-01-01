import subprocess


scripts = [
    "scripts/ingest_sheets.py",
    "scripts/ingest_academic_sql.py",
    "scripts/ingest_holidays_api.py",
    "scripts/ingest_weather_api.py"
]

for script in scripts:
    print(f"▶ Running {script}")
    subprocess.run(["python", script], check=True)

print("✅ ALL INGESTION COMPLETED")
