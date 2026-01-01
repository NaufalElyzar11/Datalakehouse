from dotenv import load_dotenv
load_dotenv()

from minio_utils import get_minio, ensure_bucket
from pathlib import Path

minio = get_minio()
ensure_bucket(minio, "metadata")

metadata_dir = Path("metadata")

for file in metadata_dir.glob("*.json"):
    minio.fput_object(
        "metadata",
        file.name,
        str(file),
        content_type="application/json"
    )
    print(f"Uploaded metadata: {file.name}")
