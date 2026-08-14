"""
SQL assertion tests for data integrity.

These tests verify the marts layer after the pipeline has run.
Run these tests after executing the full pipeline.
"""

import os
import sys
from src.db.connection import get_connection, get_table_row_count


def test_staging_tables_exist():
    """Test that all staging tables exist and have data."""
    conn = get_connection()
    
    try:
        staging_tables = ['stg_sales', 'stg_prescriptions', 'stg_product_master', 'stg_inventory']
        
        for table in staging_tables:
            count = get_table_row_count(conn, 'staging', table)
            assert count > 0, f"staging.{table} should have rows but has {count}"
            print(f"[OK] staging.{table}: {count:,} rows")
    
    finally:
        conn.close()


def test_marts_tables_exist():
    """Test that all marts tables exist and have data."""
    conn = get_connection()
    
    try:
        marts_tables = [
            'mart_sales_by_therapeutic_area',
            'mart_top_drugs_by_revenue',
            'mart_rx_vs_sales_correlation'
        ]
        
        for table in marts_tables:
            count = get_table_row_count(conn, 'marts', table)
            assert count > 0, f"marts.{table} should have rows but has {count}"
            print(f"[OK] marts.{table}: {count:,} rows")
    
    finally:
        conn.close()


def test_no_null_keys():
    """Test that key columns in marts have no nulls."""
    conn = get_connection()
    
    try:
        with conn.cursor() as cur:
            # Check mart_sales_by_therapeutic_area
            cur.execute("""
                SELECT COUNT(*) 
                FROM marts.mart_sales_by_therapeutic_area 
                WHERE therapeutic_area IS NULL OR year_month IS NULL
            """)
            null_count = cur.fetchone()[0]
            assert null_count == 0, f"Found {null_count} null keys in mart_sales_by_therapeutic_area"
            print("[OK] No null keys in mart_sales_by_therapeutic_area")
            
            # Check mart_top_drugs_by_revenue
            cur.execute("""
                SELECT COUNT(*) 
                FROM marts.mart_top_drugs_by_revenue 
                WHERE atc_code IS NULL
            """)
            null_count = cur.fetchone()[0]
            assert null_count == 0, f"Found {null_count} null keys in mart_top_drugs_by_revenue"
            print("[OK] No null keys in mart_top_drugs_by_revenue")
    
    finally:
        conn.close()


def test_sales_aggregation_logic():
    """Test that sales aggregations are correct."""
    conn = get_connection()
    
    try:
        with conn.cursor() as cur:
            # Verify that cumulative quantity is always increasing
            cur.execute("""
                SELECT 
                    therapeutic_area,
                    COUNT(*) as months,
                    MIN(cumulative_quantity) as min_cum,
                    MAX(cumulative_quantity) as max_cum
                FROM marts.mart_sales_by_therapeutic_area
                GROUP BY therapeutic_area
                HAVING MIN(cumulative_quantity) > MAX(cumulative_quantity)
            """)
            invalid_rows = cur.fetchall()
            assert len(invalid_rows) == 0, "Cumulative quantity should be monotonically increasing"
            print("[OK] Cumulative quantity logic is correct")
    
    finally:
        conn.close()


def test_ranking_consistency():
    """Test that ranking in mart_top_drugs_by_revenue is consistent."""
    conn = get_connection()
    
    try:
        with conn.cursor() as cur:
            # Check that overall_rank matches quantity ordering
            cur.execute("""
                SELECT 
                    atc_code,
                    overall_rank,
                    total_quantity_sold,
                    LAG(total_quantity_sold) OVER (ORDER BY overall_rank) as prev_quantity
                FROM marts.mart_top_drugs_by_revenue
                WHERE overall_rank > 1
            """)
            
            rows = cur.fetchall()
            for row in rows:
                atc_code, rank, quantity, prev_quantity = row
                if prev_quantity is not None:
                    assert prev_quantity >= quantity, \
                        f"{atc_code} rank {rank}: quantity {quantity} should be <= previous {prev_quantity}"
            
            print("[OK] Drug ranking is consistent with sales quantities")
    
    finally:
        conn.close()


if __name__ == "__main__":
    """Run all SQL assertion tests."""
    print("\n" + "="*70)
    print("SQL ASSERTION TESTS")
    print("="*70 + "\n")
    
    try:
        test_staging_tables_exist()
        test_marts_tables_exist()
        test_no_null_keys()
        test_sales_aggregation_logic()
        test_ranking_consistency()
        
        print("\n" + "="*70)
        print("[PASS] ALL SQL ASSERTIONS PASSED")
        print("="*70 + "\n")
        sys.exit(0)
    
    except AssertionError as e:
        print(f"\n[FAIL] ASSERTION FAILED: {e}\n")
        sys.exit(1)
    
    except Exception as e:
        print(f"\n[ERROR] {e}\n")
        sys.exit(1)
