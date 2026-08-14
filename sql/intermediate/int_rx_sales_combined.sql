-- Intermediate: Prescription-Sales Combined
-- Joins prescription data with sales for correlation analysis

DROP TABLE IF EXISTS intermediate.int_rx_sales_combined CASCADE;

CREATE TABLE intermediate.int_rx_sales_combined AS
WITH monthly_sales AS (
    SELECT 
        atc_code,
        year_month,
        SUM(quantity) as total_quantity
    FROM intermediate.int_sales_enriched
    GROUP BY atc_code, year_month
),
monthly_rx AS (
    SELECT 
        CAST(p.product_id AS INTEGER) as product_id,
        pm.atc_code,
        TO_CHAR(CAST(p.month AS DATE), 'YYYY-MM') as year_month,
        p.region,
        SUM(CAST(p.prescription_count AS INTEGER)) as total_prescriptions
    FROM staging.stg_prescriptions p
    JOIN staging.stg_product_master pm ON CAST(p.product_id AS INTEGER) = CAST(pm.product_id AS INTEGER)
    WHERE p.product_id IS NOT NULL AND p.product_id != ''
      AND pm.product_id IS NOT NULL AND pm.product_id != ''
      AND p.prescription_count IS NOT NULL AND p.prescription_count != ''
    GROUP BY CAST(p.product_id AS INTEGER), pm.atc_code, TO_CHAR(CAST(p.month AS DATE), 'YYYY-MM'), p.region
)
SELECT 
    rx.product_id,
    rx.atc_code,
    rx.year_month,
    rx.region,
    rx.total_prescriptions,
    COALESCE(s.total_quantity, 0) as total_sales_quantity,
    CASE 
        WHEN s.total_quantity > 0 THEN 
            ROUND(rx.total_prescriptions::NUMERIC / s.total_quantity, 4)
        ELSE NULL
    END as rx_to_sales_ratio
FROM monthly_rx rx
LEFT JOIN monthly_sales s ON rx.atc_code = s.atc_code AND rx.year_month = s.year_month;

CREATE INDEX idx_int_rx_sales_atc ON intermediate.int_rx_sales_combined(atc_code);
CREATE INDEX idx_int_rx_sales_month ON intermediate.int_rx_sales_combined(year_month);
CREATE INDEX idx_int_rx_sales_region ON intermediate.int_rx_sales_combined(region);

COMMENT ON TABLE intermediate.int_rx_sales_combined IS 'Monthly prescriptions joined with sales for correlation analysis';
