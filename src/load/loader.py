"""
Load Layer

Loads cleaned DataFrames into PostgreSQL staging schema.
Handles table creation and bulk inserts.
"""

import logging
import os
from datetime import datetime
from typing import Dict
import pandas as pd
from psycopg2.extensions import connection as PgConnection

from src.db.connection import init_schemas, execute_sql_file, get_table_row_count, get_engine

logger = logging.getLogger(__name__)

SQL_STAGING_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "sql", "staging")

QUARANTINE_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "quarantine")


def save_quarantined_data(rejected_tables: Dict[str, pd.DataFrame]) -> None:
    """
    Save rejected rows to quarantine directory with timestamp.
    
    Args:
        rejected_tables: Dict mapping table name to rejected DataFrame
    """
    os.makedirs(QUARANTINE_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    total_rejected = 0
    for table_name, df in rejected_tables.items():
        if df.empty:
            continue
        
        filepath = os.path.join(QUARANTINE_DIR, f"{table_name}_{timestamp}.csv")
        df.to_csv(filepath, index=False)
        logger.info(f"Quarantined {len(df):5d} rows from {table_name:20s} -> {os.path.basename(filepath)}")
        total_rejected += len(df)
    
    if total_rejected > 0:
        logger.info(f"Total quarantined: {total_rejected} rows")


def load_to_staging(cleaned_tables: Dict[str, pd.DataFrame], conn: PgConnection) -> None:
    """
    Load cleaned DataFrames to PostgreSQL staging schema.
    
    Args:
        cleaned_tables: Dict mapping table name to cleaned DataFrame
        conn: PostgreSQL connection
    """
    # Initialize schemas
    init_schemas(conn)
    
    # Get SQLAlchemy engine for pandas
    engine = get_engine()
    
    # Execute staging schema SQL files if they exist
    for table_name in cleaned_tables.keys():
        sql_file = os.path.join(SQL_STAGING_DIR, f"stg_{table_name}.sql")
        if os.path.exists(sql_file):
            execute_sql_file(conn, sql_file)
    
    # Load data to staging tables
    for table_name, df in cleaned_tables.items():
        if df.empty:
            logger.warning(f"Skipping {table_name} - no data after cleaning")
            continue
        
        staging_table = f"stg_{table_name}"
        
        # Drop and recreate table to ensure clean state
        with conn.cursor() as cur:
            cur.execute(f"DROP TABLE IF EXISTS staging.{staging_table} CASCADE;")
        conn.commit()
        
        # Use pandas to_sql with SQLAlchemy engine
        df.to_sql(
            staging_table,
            engine,
            schema='staging',
            if_exists='replace',
            index=False,
            method='multi',
            chunksize=1000
        )
        
        row_count = get_table_row_count(conn, 'staging', staging_table)
        logger.info(f"Loaded   {table_name:20s} {row_count:6,d} rows -> staging.{staging_table}")
    
    conn.commit()


def load_all(
    cleaned_tables: Dict[str, pd.DataFrame],
    rejected_tables: Dict[str, pd.DataFrame],
    conn: PgConnection
) -> None:
    """
    Main loading function: quarantine rejected data and load cleaned data to staging.
    
    Args:
        cleaned_tables: Validated DataFrames ready for loading
        rejected_tables: Rejected DataFrames with rejection reasons
        conn: PostgreSQL connection
    """
    logger.info("\nQuarantining rejected data...")
    save_quarantined_data(rejected_tables)
    
    logger.info("\nLoading to staging schema...")
    load_to_staging(cleaned_tables, conn)
    
    logger.info("✓ Load stage complete")
