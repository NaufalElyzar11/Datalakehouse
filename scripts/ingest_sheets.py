from dotenv import load_dotenv
load_dotenv()
import requests
import pandas as pd
from io import BytesIO
import os
import sys
from minio_utils import get_minio, ensure_bucket

SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
API_KEY = os.getenv("GOOGLE_API_KEY")
SHEET_NAME = "Sheet1"

if not API_KEY or not SHEET_ID:
    print("GOOGLE_SHEET_ID atau GOOGLE_API_KEY tidak terbaca")
    sys.exit(1)

URL = f"https://sheets.googleapis.com/v4/spreadsheets/{SHEET_ID}/values/{SHEET_NAME}?key={API_KEY}"
resp = requests.get(URL).json()

if "values" not in resp:
    print("Gagal mengambil data Google Sheets")
    print(resp)
    sys.exit(1)

df = pd.DataFrame(resp["values"][1:], columns=resp["values"][0])
csv_bytes = df.to_csv(index=False).encode()
minio = get_minio()
ensure_bucket(minio, "bronze")

minio.put_object(
    "bronze",
    "mlbb/matches.csv",
    BytesIO(csv_bytes),
    length=len(csv_bytes),
    content_type="text/csv"
)
print("Google Sheets berhasil di-ingest ke MinIO (bronze/mlbb/matches.csv)")
