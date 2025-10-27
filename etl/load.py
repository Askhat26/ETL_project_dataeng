
import boto3
from botocore.exceptions import ClientError
from pathlib import Path
import logging
from configs.config import settings

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

def upload_file_to_s3(local_path: str, s3_key: str) -> str:
    if not settings.S3_BUCKET:
        raise ValueError("S3_BUCKET is not set in environment.")
    session = boto3.session.Session(
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID or None,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY or None,
        region_name=settings.AWS_REGION or None
    )
    s3 = session.client("s3")
    try:
        logger.info(f"Uploading {local_path} to s3://{settings.S3_BUCKET}/{s3_key}")
        s3.upload_file(local_path, settings.S3_BUCKET, s3_key)
    except ClientError as e:
        logger.exception("Failed to upload to S3")
        raise
    logger.info("Upload complete")
    return f"s3://{settings.S3_BUCKET}/{s3_key}"

def run_load(local_processed_path: str) -> str:
    p = Path(local_processed_path)
    if not p.exists():
        raise FileNotFoundError(f"Processed file not found at {local_processed_path}")
    
    import time
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    s3_key = f"twitter/processed/{timestamp}-{p.name}"
    return upload_file_to_s3(str(p), s3_key)
