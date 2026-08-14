"""
Transformation Layer

Runs SQL transformations to build intermediate and marts layers.
Executes layered SQL: staging → intermediate → marts
"""

import logging
import os
from typing import List
from psycopg2.extensions import connection as PgConnection

from src.db.connection import execute_sql_file, get_table_row_count

logger = logging.getLogger(__name__)

SQL_BASE_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "sql")

TRANSFORMATION_LAYERS = {
    "intermediate": [
        "int_sales_enriched.sql",
        "int_rx_sales_combined.sql",
    ],
    "marts": [
        "mart_sales_by_therapeutic_area.sql",
        "mart_top_drugs_by_revenue.sql",
        "mart_rx_vs_sales_correlation.sql",
    ]
}


def run_sql_layer(conn: PgConnection, layer: str, sql_files: List[str]) -> None:
    """
    Execute SQL files for a specific transformation layer.
    
    Args:
        conn: PostgreSQL connection
        layer: Layer name (intermediate or marts)
        sql_files: List of SQL filenames to execute
    """
    layer_dir = os.path.join(SQL_BASE_DIR, layer)
    
    logger.info(f"\nBuilding {layer} layer...")
    
    for sql_file in sql_files:
        filepath = os.path.join(layer_dir, sql_file)
        
        if not os.path.exists(filepath):
            logger.warning(f"SQL file not found: {filepath}")
            continue
        
        logger.info(f"  Executing {sql_file}...")
        execute_sql_file(conn, filepath)
        
        # Extract table name from filename
        table_name = sql_file.replace(".sql", "")
        
        try:
            row_count = get_table_row_count(conn, layer, table_name)
            logger.info(f"    ✓ {layer}.{table_name}: {row_count:,} rows")
        except Exception as e:
            logger.warning(f"    Could not count rows for {layer}.{table_name}: {e}")


def run_transformations(conn: PgConnection) -> None:
    """
    Execute all SQL transformations in order: intermediate → marts.
    
    Args:
        conn: PostgreSQL connection
    """
    logger.info("\n" + "="*70)
    logger.info("SQL TRANSFORMATIONS")
    logger.info("="*70)
    
    for layer, sql_files in TRANSFORMATION_LAYERS.items():
        run_sql_layer(conn, layer, sql_files)
    
    logger.info("\n✓ All transformations complete")
