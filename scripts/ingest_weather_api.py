from dotenv import load_dotenv
load_dotenv()

import requests
import pandas as pd
from io import BytesIO
from datetime import datetime, timedelta

from minio_utils import get_minio, ensure_bucket

LAT = -3.3199
LON = 114.5908

url = (
    "https://api.open-meteo.com/v1/forecast"
    f"?latitude={LAT}&longitude={LON}"
    "&daily=precipitation_sum,weathercode"
    "&timezone=Asia/Jakarta"
)

r = requests.get(url).json()

dates = r["daily"]["time"]
rain = r["daily"]["precipitation_sum"]

records = []
for d, p in zip(dates, rain):
    records.append({
        "date": d,
        "rain": p > 0
    })

df = pd.DataFrame(records)
csv = df.to_csv(index=False).encode()

minio = get_minio()
ensure_bucket(minio, "bronze")

minio.put_object(
    "bronze",
    "weather/weather.csv",
    BytesIO(csv),
    length=len(csv),
    content_type="text/csv"
)

print("Weather (Open-Meteo) berhasil di-ingest ke MinIO")
