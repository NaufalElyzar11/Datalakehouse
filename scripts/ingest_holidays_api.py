from dotenv import load_dotenv
load_dotenv()

import requests
import pandas as pd
from io import BytesIO
from datetime import datetime

from minio_utils import get_minio, ensure_bucket

START_YEAR = 2023
END_YEAR = datetime.now().year

records = []

for year in range(START_YEAR, END_YEAR + 1):
    url = f"https://date.nager.at/api/v3/PublicHolidays/{year}/ID"
    resp = requests.get(url).json()

    for h in resp:
        records.append({
            "date": h["date"],
            "holiday_name": h["localName"],
            "is_holiday": True
        })

df = pd.DataFrame(records)

csv = df.to_csv(index=False).encode()

minio = get_minio()
ensure_bucket(minio, "bronze")

minio.put_object(
    "bronze",
    "holiday/holiday.csv",
    BytesIO(csv),
    length=len(csv),
    content_type="text/csv"
)

print(f"Holiday data {START_YEAR}-{END_YEAR} ingested")
