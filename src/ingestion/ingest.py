"""
Ingestion Layer

Reads raw pharma data sources (CSV/JSON) into pandas DataFrames.
No validation or transformation - just loads what's on disk and reports metrics.
"""

import logging
import os
import json
import pandas as pd
from typing import Dict

logger = logging.getLogger(__name__)

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "raw")

RAW_FILES = {
    "sales": "sales_raw.csv",
    "prescriptions": "prescriptions_raw.csv",
    "product_master": "product_master.csv",
    "inventory": "inventory_raw.json",
}


def ingest_csv(filepath: str, name: str) -> pd.DataFrame:
    """Read a CSV file into a DataFrame."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Missing raw source file: {filepath}")
    
    # Read as strings to preserve raw data
    df = pd.read_csv(filepath, dtype=str, keep_default_na=False)
    logger.info(f"Ingested {name:20s} {len(df):6,d} rows  <- {os.path.basename(filepath)}")
    
    return df


def ingest_json(filepath: str, name: str) -> pd.DataFrame:
    """Read a JSON file into a DataFrame."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Missing raw source file: {filepath}")
    
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    df = pd.DataFrame(data)
    logger.info(f"Ingested {name:20s} {len(df):6,d} rows  <- {os.path.basename(filepath)}")
    
    return df


def ingest_raw_data(raw_dir: str = RAW_DIR) -> Dict[str, pd.DataFrame]:
    """
    Read all raw data sources into DataFrames.
    
    Returns:
        Dict mapping table name to DataFrame
    """
    frames: Dict[str, pd.DataFrame] = {}
    
    for name, filename in RAW_FILES.items():
        filepath = os.path.join(raw_dir, filename)
        
        try:
            if filename.endswith('.csv'):
                frames[name] = ingest_csv(filepath, name)
            elif filename.endswith('.json'):
                frames[name] = ingest_json(filepath, name)
            else:
                logger.warning(f"Unknown file format: {filename}")
        except FileNotFoundError as e:
            logger.error(f"Cannot ingest {name}: {e}")
            if name == "sales":
                logger.error("Please download salesdaily.csv from Kaggle and save as data/raw/sales_raw.csv")
            raise
    
    return frames


def log_ingestion_summary(frames: Dict[str, pd.DataFrame]) -> None:
    """Log summary statistics for ingested data."""
    logger.info("\nIngestion Summary:")
    logger.info("─" * 60)
    
    total_rows = 0
    for name, df in frames.items():
        row_count = len(df)
        col_count = len(df.columns)
        total_rows += row_count
        logger.info(f"  {name:20s} {row_count:6,d} rows × {col_count:2d} columns")
    
    logger.info("─" * 60)
    logger.info(f"  {'TOTAL':20s} {total_rows:6,d} rows")
    logger.info("")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    frames = ingest_raw_data()
    log_ingestion_summary(frames)
