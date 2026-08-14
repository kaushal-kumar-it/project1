"""
PharmaFlow Analytics Pipeline

Main orchestrator that runs the complete end-to-end pipeline:
1. Ingestion: Read raw data sources
2. Data Quality: Validate and score data quality
3. Load: Quarantine rejected data, load clean data to staging
4. Transform: Build intermediate and marts layers
5. Report: Log quality scores and metrics

Usage:
    python -m src.pipeline
"""

import logging
import time
import sys
from datetime import datetime

from src.ingestion.ingest import ingest_raw_data, log_ingestion_summary
from src.quality.rules import validate_all_tables
from src.quality.scorer import calculate_quality_score, log_quality_score
from src.load.loader import load_all
from src.transform.transformer import run_transformations
from src.db.connection import get_connection

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)


def print_banner():
    """Print pipeline banner."""
    print("\n" + "="*70)
    print("     ____  _                            _____ _                ")
    print("    |  _ \\| |__   __ _ _ __ _ __ ___   |  ___| | _____      __")
    print("    | |_) | '_ \\ / _` | '__| '_ ` _ \\  | |_  | |/ _ \\ \\ /\\ / /")
    print("    |  __/| | | | (_| | |  | | | | | | |  _| | | (_) \\ V  V / ")
    print("    |_|   |_| |_|\\__,_|_|  |_| |_| |_| |_|   |_|\\___/ \\_/\\_/  ")
    print("                                                                ")
    print("    Analytics Pipeline - End-to-End Pharma Data Processing")
    print("="*70 + "\n")


def log_stage_summary(stage_name: str, elapsed: float, success: bool = True):
    """Log completion of a pipeline stage."""
    status = "COMPLETE" if success else "FAILED"
    logger.info(f"\n[{status}] Stage '{stage_name}' completed in {elapsed:.2f}s")


def run_pipeline() -> int:
    """
    Run the complete pipeline.
    
    Returns:
        0 if successful, 1 if failed
    """
    print_banner()
    
    pipeline_start = time.time()
    logger.info(f"Pipeline started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    conn = None
    
    try:
        # ===== STAGE 1: INGESTION =====
        logger.info("\n" + "="*70)
        logger.info("STAGE 1/4: INGESTION")
        logger.info("="*70)
        
        stage_start = time.time()
        raw_frames = ingest_raw_data()
        log_ingestion_summary(raw_frames)
        log_stage_summary("Ingestion", time.time() - stage_start)
        
        # ===== STAGE 2: DATA QUALITY =====
        logger.info("\n" + "="*70)
        logger.info("STAGE 2/4: DATA QUALITY VALIDATION")
        logger.info("="*70)
        
        stage_start = time.time()
        cleaned_tables, rejected_tables, validation_stats = validate_all_tables(raw_frames)
        
        # Calculate and log quality score
        quality_score = calculate_quality_score(validation_stats)
        logger.info(f"\n{'='*70}")
        logger.info(f"QUALITY SCORE: {quality_score}% of rows passed all validation rules")
        logger.info(f"{'='*70}")
        
        log_quality_score(quality_score, validation_stats)
        log_stage_summary("Data Quality", time.time() - stage_start)
        
        # ===== STAGE 3: LOAD =====
        logger.info("\n" + "="*70)
        logger.info("STAGE 3/4: LOAD TO DATABASE")
        logger.info("="*70)
        
        stage_start = time.time()
        conn = get_connection()
        load_all(cleaned_tables, rejected_tables, conn)
        log_stage_summary("Load", time.time() - stage_start)
        
        # ===== STAGE 4: TRANSFORM =====
        logger.info("\n" + "="*70)
        logger.info("STAGE 4/4: SQL TRANSFORMATIONS")
        logger.info("="*70)
        
        stage_start = time.time()
        run_transformations(conn)
        log_stage_summary("Transform", time.time() - stage_start)
        
        # ===== PIPELINE COMPLETE =====
        pipeline_elapsed = time.time() - pipeline_start
        
        print("\n" + "="*70)
        print("PIPELINE COMPLETED SUCCESSFULLY")
        print("="*70)
        print(f"Total runtime: {pipeline_elapsed:.2f}s")
        print(f"Quality score: {quality_score}%")
        print(f"Dashboard: http://localhost:3000")
        print(f"API: http://localhost:5000/api/marts/sales_summary")
        print("="*70 + "\n")
        
        return 0
        
    except FileNotFoundError as e:
        logger.error(f"\nPipeline failed: {e}")
        logger.error("\nPlease ensure all required data files are present:")
        logger.error("  1. Download salesdaily.csv from Kaggle")
        logger.error("  2. Run: python scripts/generate_pharma_data.py")
        return 1
        
    except Exception as e:
        logger.error(f"\nPipeline failed with error: {e}", exc_info=True)
        return 1
        
    finally:
        if conn:
            conn.close()
            logger.info("Database connection closed")


if __name__ == "__main__":
    sys.exit(run_pipeline())
