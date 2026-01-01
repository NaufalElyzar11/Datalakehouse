from dotenv import load_dotenv
load_dotenv()

from minio import Minio
import os

minio = Minio(
    os.getenv("MINIO_ENDPOINT"),
    access_key=os.getenv("MINIO_ACCESS_KEY"),
    secret_key=os.getenv("MINIO_SECRET_KEY"),
    secure=False
)

for bucket in ["bronze"]:
    if not minio.bucket_exists(bucket):
        minio.make_bucket(bucket)
        print(f"✅ Bucket {bucket} dibuat")
