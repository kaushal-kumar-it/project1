-- Mart: Sales by Therapeutic Area
-- Monthly revenue trends by therapeutic category with window functions

DROP TABLE IF EXISTS marts.mart_sales_by_therapeutic_area CASCADE;

CREATE TABLE marts.mart_sales_by_therapeutic_area AS
WITH monthly_sales AS (
    SELECT 
        therapeutic_area,
        year_month,
        MIN(sale_date) as month_start_date,
        SUM(quantity) as total_quantity,
        COUNT(*) as transaction_count,
        AVG(quantity) as avg_daily_quantity
    FROM intermediate.int_sales_enriched
    WHERE therapeutic_area IS NOT NULL
    GROUP BY therapeutic_area, year_month
)
SELECT 
    therapeutic_area,
    year_month,
    month_start_date,
    total_quantity,
    transaction_count,
    ROUND(avg_daily_quantity, 2) as avg_daily_quantity,
    -- Running total by therapeutic area
    SUM(total_quantity) OVER (
        PARTITION BY therapeutic_area 
        ORDER BY year_month
    ) as cumulative_quantity,
    -- Month-over-month growth
    LAG(total_quantity) OVER (
        PARTITION BY therapeutic_area 
        ORDER BY year_month
    ) as prev_month_quantity,
    ROUND(
        100.0 * (total_quantity - LAG(total_quantity) OVER (
            PARTITION BY therapeutic_area 
            ORDER BY year_month
        )) / NULLIF(LAG(total_quantity) OVER (
            PARTITION BY therapeutic_area 
            ORDER BY year_month
        ), 0),
        2
    ) as mom_growth_pct
FROM monthly_sales
ORDER BY therapeutic_area, year_month;

CREATE INDEX idx_mart_sales_therapeutic ON marts.mart_sales_by_therapeutic_area(therapeutic_area);
CREATE INDEX idx_mart_sales_month ON marts.mart_sales_by_therapeutic_area(year_month);

COMMENT ON TABLE marts.mart_sales_by_therapeutic_area IS 'Monthly sales trends by therapeutic area with growth metrics';
