
import os
from pathlib import Path
import logging
from configs.config import settings

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

def extract_from_local():
    """
    Look for RAW file in RAW_DIR and copy it (or just ensure it exists).
    Return full path to raw file.
    """
    raw_dir = Path(settings.RAW_DIR)
    raw_file = raw_dir / settings.RAW_FILENAME

    if not raw_file.exists():
        raise FileNotFoundError(
            f"Raw file not found at {raw_file}. Place your Kaggle CSV there "
            "or use the Kaggle API option (set KAGGLE_USERNAME and KAGGLE_KEY)."
        )

    logger.info(f"Found raw file: {raw_file}")
    return str(raw_file)

def extract_with_kaggle(dataset: str, file_in_dataset: str = None):
    """
    Optional: download dataset using kaggle API (requires kaggle package and creds).
    dataset example: 'sudalairajkumar/twitter-largest-dataset'
    """
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except Exception as e:
        raise RuntimeError("kaggle package not installed. Install it or place the file in data/raw.") from e

    api = KaggleApi()
    api.authenticate()
    raw_dir = Path(settings.RAW_DIR)
    raw_dir.mkdir(parents=True, exist_ok=True)

    logger.info(f"Downloading {dataset} into {raw_dir} ...")
    api.dataset_download_files(dataset, path=str(raw_dir), unzip=True)

    if file_in_dataset:
        candidate = raw_dir / file_in_dataset
        if not candidate.exists():
            raise FileNotFoundError(f"{file_in_dataset} not found in downloaded dataset.")
        return str(candidate)

    # fallback: try configured RAW_FILENAME
    return extract_from_local()

# Small helper used by DAG
def run_extract(use_kaggle=False, kaggle_dataset=None, kaggle_file=None):
    if use_kaggle:
        return extract_with_kaggle(kaggle_dataset, file_in_dataset=kaggle_file)
    else:
        return extract_from_local()
