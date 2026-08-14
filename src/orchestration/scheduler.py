"""
Pipeline Scheduler using APScheduler

Orchestrates scheduled pipeline runs with retry logic.
Configurable via environment variables.

Usage:
    python -m src.orchestration.scheduler
"""

import logging
import os
from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from src.pipeline import run_pipeline

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)


def scheduled_pipeline_job():
    """
    Wrapper function for scheduled pipeline runs.
    Includes retry logic and error handling.
    """
    logger.info("\n" + "="*70)
    logger.info("SCHEDULED PIPELINE RUN STARTED")
    logger.info("="*70)
    
    max_retries = 1
    retry_count = 0
    
    while retry_count <= max_retries:
        try:
            if retry_count > 0:
                logger.info(f"Retry attempt {retry_count}/{max_retries}...")
            
            result = run_pipeline()
            
            if result == 0:
                logger.info("✓ Scheduled pipeline run completed successfully")
                return
            else:
                raise Exception("Pipeline returned non-zero exit code")
        
        except Exception as e:
            retry_count += 1
            if retry_count > max_retries:
                logger.error(f"✗ Pipeline failed after {max_retries} retries: {e}")
                # In production, send alert here (email, Slack, etc.)
                return
            else:
                logger.warning(f"Pipeline failed, will retry: {e}")
                import time
                time.sleep(60)  # Wait 60 seconds before retry


def start_scheduler():
    """
    Start the APScheduler with configured cron schedule.
    """
    scheduler = BlockingScheduler()
    
    # Get schedule from environment or use default (daily at 2 AM)
    cron_schedule = os.getenv('SCHEDULER_CRON', '0 2 * * *')
    logger.info(f"Scheduler cron: {cron_schedule}")
    
    # Parse cron schedule
    cron_parts = cron_schedule.split()
    if len(cron_parts) != 5:
        logger.error("Invalid cron schedule format. Using default: 0 2 * * *")
        cron_parts = ['0', '2', '*', '*', '*']
    
    minute, hour, day, month, day_of_week = cron_parts
    
    trigger = CronTrigger(
        minute=minute,
        hour=hour,
        day=day,
        month=month,
        day_of_week=day_of_week
    )
    
    scheduler.add_job(
        scheduled_pipeline_job,
        trigger=trigger,
        id='pharmaflow_pipeline',
        name='PharmaFlow Analytics Pipeline',
        replace_existing=True
    )
    
    logger.info("\n" + "="*70)
    logger.info("PHARMAFLOW PIPELINE SCHEDULER")
    logger.info("="*70)
    logger.info(f"Schedule: {cron_schedule}")
    logger.info(f"Next run: {scheduler.get_jobs()[0].next_run_time}")
    logger.info("="*70 + "\n")
    logger.info("Scheduler started. Press Ctrl+C to exit.\n")
    
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("\nScheduler stopped by user")


if __name__ == "__main__":
    enable_scheduler = os.getenv('ENABLE_SCHEDULER', 'false').lower() == 'true'
    
    if not enable_scheduler:
        logger.info("Scheduler is disabled. Set ENABLE_SCHEDULER=true to enable.")
        logger.info("Running pipeline once instead...")
        run_pipeline()
    else:
        start_scheduler()
