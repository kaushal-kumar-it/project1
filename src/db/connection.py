"""
PostgreSQL Database Connection Manager

Handles connections to PostgreSQL with layered schemas:
- staging: 1:1 with raw sources
- intermediate: joined and enriched data
- marts: final analytics-ready tables
"""

import os
import logging
import psycopg2
from psycopg2.extensions import connection as PgConnection
from sqlalchemy import create_engine
from typing import Optional

logger = logging.getLogger(__name__)


def get_connection_params() -> dict:
    """Get database connection parameters from environment variables."""
    return {
        "host": os.getenv("POSTGRES_HOST", "localhost"),
        "port": os.getenv("POSTGRES_PORT", "5432"),
        "database": os.getenv("POSTGRES_DB", "pharmaflow"),
        "user": os.getenv("POSTGRES_USER", "pharmaflow_user"),
        "password": os.getenv("POSTGRES_PASSWORD", "pharmaflow_pass")
    }


def get_connection() -> PgConnection:
    """Create a PostgreSQL database connection."""
    params = get_connection_params()
    
    try:
        conn = psycopg2.connect(**params)
        logger.info(f"Connected to PostgreSQL: {params['host']}:{params['port']}/{params['database']}")
        return conn
    except psycopg2.Error as e:
        logger.error(f"Failed to connect to PostgreSQL: {e}")
        raise


def get_engine():
    """Create a SQLAlchemy engine for pandas compatibility."""
    params = get_connection_params()
    connection_string = f"postgresql://{params['user']}:{params['password']}@{params['host']}:{params['port']}/{params['database']}"
    return create_engine(connection_string)


def init_schemas(conn: PgConnection) -> None:
    """
    Initialize the three-layer schema structure.
    Creates schemas if they don't exist.
    """
    schemas = ["staging", "intermediate", "marts"]
    
    with conn.cursor() as cur:
        for schema in schemas:
            cur.execute(f"CREATE SCHEMA IF NOT EXISTS {schema};")
        conn.commit()
    
    logger.info(f"Initialized schemas: {', '.join(schemas)}")


def execute_sql_file(conn: PgConnection, filepath: str) -> None:
    """
    Execute SQL statements from a file.
    
    Args:
        conn: Database connection
        filepath: Path to SQL file
    """
    if not os.path.exists(filepath):
        logger.warning(f"SQL file not found: {filepath}")
        return
    
    with open(filepath, 'r', encoding='utf-8') as f:
        sql = f.read()
    
    with conn.cursor() as cur:
        cur.execute(sql)
        conn.commit()
    
    logger.info(f"Executed SQL file: {filepath}")


def get_table_row_count(conn: PgConnection, schema: str, table: str) -> int:
    """Get row count for a table."""
    with conn.cursor() as cur:
        cur.execute(f"SELECT COUNT(*) FROM {schema}.{table};")
        count = cur.fetchone()[0]
    return count
