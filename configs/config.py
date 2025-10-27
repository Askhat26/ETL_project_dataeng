
import os
from dataclasses import dataclass

@dataclass
class Settings:
    # Local paths
    RAW_DIR: str = os.environ.get("RAW_DIR", "/opt/airflow/data/raw")
    PROCESSED_DIR: str = os.environ.get("PROCESSED_DIR", "/opt/airflow/data/processed")
    RAW_FILENAME: str = os.environ.get("RAW_FILENAME", "twitter_kaggle.csv")
    PROCESSED_FILENAME: str = os.environ.get("PROCESSED_FILENAME", "twitter_processed.csv")

    # AWS / S3
    AWS_ACCESS_KEY_ID: str = os.environ.get("AWS_ACCESS_KEY_ID", "")
    AWS_SECRET_ACCESS_KEY: str = os.environ.get("AWS_SECRET_ACCESS_KEY", "")
    AWS_REGION: str = os.environ.get("AWS_REGION", "us-east-1")
    S3_BUCKET: str = os.environ.get("S3_BUCKET", "")

    

settings = Settings()
