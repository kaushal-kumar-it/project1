"""
PharmaFlow API Server

FastAPI REST API that exposes data from PostgreSQL marts layer.
Provides endpoints for dashboard visualization and data access.
"""

import os
import json
from datetime import datetime
from typing import Optional, List
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2.pool import SimpleConnectionPool
from contextlib import contextmanager

app = FastAPI(title="PharmaFlow API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database connection pool
db_pool = SimpleConnectionPool(
    minconn=1,
    maxconn=10,
    host=os.getenv("POSTGRES_HOST", "localhost"),
    port=int(os.getenv("POSTGRES_PORT", 5432)),
    database=os.getenv("POSTGRES_DB", "pharmaflow"),
    user=os.getenv("POSTGRES_USER", "pharmaflow_user"),
    password=os.getenv("POSTGRES_PASSWORD", "pharmaflow_pass"),
)


@contextmanager
def get_db_connection():
    """Context manager for database connections."""
    conn = db_pool.getconn()
    try:
        yield conn
    finally:
        db_pool.putconn(conn)


@app.on_event("startup")
async def startup_event():
    """Test database connection on startup."""
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT NOW()")
                result = cur.fetchone()
                print(f"[OK] Database connected: {result[0]}")
    except Exception as e:
        print(f"[ERROR] Database connection failed: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Close all database connections on shutdown."""
    db_pool.closeall()
    print("Database connections closed")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.get("/api/marts/sales_summary")
async def get_sales_summary():
    """Get overall sales summary statistics."""
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        COUNT(DISTINCT therapeutic_area) as therapeutic_areas_count,
                        SUM(total_quantity) as total_quantity_sold,
                        COUNT(DISTINCT year_month) as months_of_data,
                        MIN(month_start_date) as earliest_date,
                        MAX(month_start_date) as latest_date
                    FROM marts.mart_sales_by_therapeutic_area
                """)
                result = cur.fetchone()
                return dict(result) if result else {}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/marts/sales_by_therapeutic_area")
async def get_sales_by_therapeutic_area(
    therapeutic_area: Optional[str] = None,
    limit: int = Query(default=100, ge=1, le=1000)
):
    """Get sales data by therapeutic area over time."""
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                query = """
                    SELECT 
                        therapeutic_area,
                        year_month,
                        month_start_date,
                        total_quantity,
                        transaction_count,
                        avg_daily_quantity,
                        cumulative_quantity,
                        mom_growth_pct
                    FROM marts.mart_sales_by_therapeutic_area
                """
                
                params = []
                if therapeutic_area:
                    query += " WHERE therapeutic_area = %s"
                    params.append(therapeutic_area)
                
                query += " ORDER BY year_month DESC LIMIT %s"
                params.append(limit)
                
                cur.execute(query, params)
                results = cur.fetchall()
                return [dict(row) for row in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/marts/top_drugs")
async def get_top_drugs(limit: int = Query(default=10, ge=1, le=100)):
    """Get top drugs by revenue."""
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT 
                        atc_code,
                        therapeutic_area,
                        manufacturer,
                        total_quantity_sold,
                        avg_daily_quantity,
                        days_sold,
                        overall_rank,
                        rank_in_therapeutic_area
                    FROM marts.mart_top_drugs_by_revenue
                    ORDER BY overall_rank
                    LIMIT %s
                """, (limit,))
                results = cur.fetchall()
                return [dict(row) for row in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/marts/rx_vs_sales_correlation")
async def get_rx_vs_sales_correlation(
    atc_code: Optional[str] = None,
    limit: int = Query(default=100, ge=1, le=1000)
):
    """Get prescription vs sales correlation data."""
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                query = """
                    SELECT 
                        atc_code,
                        therapeutic_area,
                        year_month,
                        total_rx,
                        total_sales,
                        avg_rx_sales_ratio,
                        ratio_3month_ma,
                        trend
                    FROM marts.mart_rx_vs_sales_correlation
                """
                
                params = []
                if atc_code:
                    query += " WHERE atc_code = %s"
                    params.append(atc_code)
                
                query += " ORDER BY year_month DESC LIMIT %s"
                params.append(limit)
                
                cur.execute(query, params)
                results = cur.fetchall()
                return [dict(row) for row in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/quality/score_history")
async def get_quality_score_history():
    """Get historical quality scores."""
    try:
        quality_log_path = Path(__file__).parent.parent / "data" / "quality_scores.json"
        
        if not quality_log_path.exists():
            return []
        
        with open(quality_log_path, 'r') as f:
            quality_log = json.load(f)
        
        # Return last 50 entries
        return quality_log[-50:]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/quality/quarantined_rows")
async def get_quarantined_rows():
    """Get information about quarantined data files."""
    try:
        quarantine_dir = Path(__file__).parent.parent / "data" / "quarantine"
        
        if not quarantine_dir.exists():
            return []
        
        csv_files = sorted(
            [f for f in quarantine_dir.glob("*.csv")],
            reverse=True
        )[:5]  # Latest 5 files
        
        quarantined_data = []
        for file_path in csv_files:
            table_name = file_path.stem.split('_')[0]
            timestamp = file_path.stem.replace(f"{table_name}_", "")
            
            quarantined_data.append({
                "table": table_name,
                "timestamp": timestamp,
                "filename": file_path.name,
                "size": file_path.stat().st_size
            })
        
        return quarantined_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/reference/therapeutic_areas")
async def get_therapeutic_areas():
    """Get list of all therapeutic areas."""
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT DISTINCT therapeutic_area
                    FROM marts.mart_sales_by_therapeutic_area
                    ORDER BY therapeutic_area
                """)
                results = cur.fetchall()
                return [row[0] for row in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("API_PORT", 5000))
    
    print("\n" + "=" * 60)
    print("  PharmaFlow API Server")
    print("=" * 60)
    print(f"  Server running on: http://localhost:{port}")
    print(f"  Health check: http://localhost:{port}/health")
    print(f"  API docs: http://localhost:{port}/docs")
    print(f"  Sales summary: http://localhost:{port}/api/marts/sales_summary")
    print("=" * 60 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=port)
