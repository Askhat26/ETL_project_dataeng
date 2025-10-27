
import pandas as pd
from pathlib import Path
import logging
from configs.config import settings

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

def basic_clean(df: pd.DataFrame) -> pd.DataFrame:
    
    # - drop duplicate tweets
    # - normalize column names
    # - parse created_at
    # - drop rows with missing text
    df = df.copy()
    df.columns = [c.strip() for c in df.columns]
    if 'created_at' in df.columns:
        df['created_at'] = pd.to_datetime(df['created_at'], errors='coerce')
    # drop duplicates based on tweet id or text
    id_cols = [c for c in ['id', 'tweet_id'] if c in df.columns]
    if id_cols:
        df = df.drop_duplicates(subset=id_cols)
    else:
        df = df.drop_duplicates(subset=['text'] if 'text' in df.columns else None)
    # drop rows without text
    if 'text' in df.columns:
        df = df[~df['text'].isna()]
    # trim whitespace from text-like columns
    for c in df.select_dtypes(include='object').columns:
        df[c] = df[c].str.strip()
    return df

def transform(input_path: str) -> str:
    """
    Read raw CSV, transform, write processed CSV.
    Returns path to processed file.
    """
    processed_dir = Path(settings.PROCESSED_DIR)
    processed_dir.mkdir(parents=True, exist_ok=True)
    out_path = processed_dir / settings.PROCESSED_FILENAME

    # read - try csv, then fallback to parquet
    try:
        df = pd.read_csv(input_path, low_memory=False)
    except Exception:
        df = pd.read_parquet(input_path)

    logger.info(f"Raw rows: {len(df)}")
    df_clean = basic_clean(df)
    logger.info(f"Clean rows: {len(df_clean)}")

    # Save output as CSV (or parquet if you prefer)
    df_clean.to_csv(out_path, index=False)
    logger.info(f"Wrote processed file to {out_path}")
    return str(out_path)
