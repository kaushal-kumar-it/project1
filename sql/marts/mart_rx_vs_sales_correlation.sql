-- Mart: Prescription vs Sales Correlation
-- Analyzes relationship between prescriptions and sales

DROP TABLE IF EXISTS marts.mart_rx_vs_sales_correlation CASCADE;

CREATE TABLE marts.mart_rx_vs_sales_correlation AS
WITH regional_stats AS (
    SELECT 
        atc_code,
        region,
        year_month,
        total_prescriptions,
        total_sales_quantity,
        rx_to_sales_ratio
    FROM intermediate.int_rx_sales_combined
    WHERE total_prescriptions > 0 AND total_sales_quantity > 0
),
atc_aggregates AS (
    SELECT 
        atc_code,
        year_month,
        COUNT(DISTINCT region) as regions_with_data,
        SUM(total_prescriptions) as total_rx,
        SUM(total_sales_quantity) as total_sales,
        AVG(rx_to_sales_ratio) as avg_rx_sales_ratio,
        STDDEV(rx_to_sales_ratio) as stddev_rx_sales_ratio
    FROM regional_stats
    GROUP BY atc_code, year_month
)
SELECT 
    a.atc_code,
    a.year_month,
    a.regions_with_data,
    a.total_rx,
    a.total_sales,
    ROUND(a.avg_rx_sales_ratio, 4) as avg_rx_sales_ratio,
    ROUND(a.stddev_rx_sales_ratio, 4) as stddev_rx_sales_ratio,
    -- Moving average of ratio over 3 months
    ROUND(
        AVG(a.avg_rx_sales_ratio) OVER (
            PARTITION BY a.atc_code 
            ORDER BY a.year_month 
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ),
        4
    ) as ratio_3month_ma,
    -- Trend: is ratio increasing or decreasing?
    CASE 
        WHEN LAG(a.avg_rx_sales_ratio, 1) OVER (
            PARTITION BY a.atc_code ORDER BY a.year_month
        ) < a.avg_rx_sales_ratio THEN 'Increasing'
        WHEN LAG(a.avg_rx_sales_ratio, 1) OVER (
            PARTITION BY a.atc_code ORDER BY a.year_month
        ) > a.avg_rx_sales_ratio THEN 'Decreasing'
        ELSE 'Stable'
    END as trend,
    p.therapeutic_area
FROM atc_aggregates a
LEFT JOIN staging.stg_product_master p ON a.atc_code = p.atc_code
WHERE p.therapeutic_area IS NOT NULL
ORDER BY a.atc_code, a.year_month;

CREATE INDEX idx_mart_rx_corr_atc ON marts.mart_rx_vs_sales_correlation(atc_code);
CREATE INDEX idx_mart_rx_corr_month ON marts.mart_rx_vs_sales_correlation(year_month);

COMMENT ON TABLE marts.mart_rx_vs_sales_correlation IS 'Prescription-to-sales correlation analysis with trends';
