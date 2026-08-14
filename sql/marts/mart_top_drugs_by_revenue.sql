-- Mart: Top Drugs by Revenue
-- Ranked performance of drugs/ATC categories using window functions

DROP TABLE IF EXISTS marts.mart_top_drugs_by_revenue CASCADE;

CREATE TABLE marts.mart_top_drugs_by_revenue AS
WITH drug_performance AS (
    SELECT 
        atc_code,
        therapeutic_area,
        manufacturer,
        COUNT(DISTINCT sale_date) as days_sold,
        SUM(quantity) as total_quantity_sold,
        AVG(quantity) as avg_daily_quantity,
        MIN(sale_date) as first_sale_date,
        MAX(sale_date) as last_sale_date
    FROM intermediate.int_sales_enriched
    WHERE therapeutic_area IS NOT NULL
    GROUP BY atc_code, therapeutic_area, manufacturer
)
SELECT 
    atc_code,
    therapeutic_area,
    manufacturer,
    days_sold,
    total_quantity_sold,
    ROUND(avg_daily_quantity, 2) as avg_daily_quantity,
    first_sale_date,
    last_sale_date,
    -- Overall rank by total quantity
    RANK() OVER (ORDER BY total_quantity_sold DESC) as overall_rank,
    -- Rank within therapeutic area
    RANK() OVER (
        PARTITION BY therapeutic_area 
        ORDER BY total_quantity_sold DESC
    ) as rank_in_therapeutic_area,
    -- Percentile within therapeutic area
    ROUND(
        PERCENT_RANK() OVER (
            PARTITION BY therapeutic_area 
            ORDER BY total_quantity_sold
        )::NUMERIC * 100,
        2
    ) as percentile_in_therapeutic_area
FROM drug_performance
ORDER BY total_quantity_sold DESC;

CREATE INDEX idx_mart_top_drugs_atc ON marts.mart_top_drugs_by_revenue(atc_code);
CREATE INDEX idx_mart_top_drugs_therapeutic ON marts.mart_top_drugs_by_revenue(therapeutic_area);
CREATE INDEX idx_mart_top_drugs_rank ON marts.mart_top_drugs_by_revenue(overall_rank);

COMMENT ON TABLE marts.mart_top_drugs_by_revenue IS 'Drug performance rankings with window function metrics';
