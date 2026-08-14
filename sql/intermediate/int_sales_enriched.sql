-- Intermediate: Sales Enriched
-- Unpivots sales by ATC category and enriches with product details

DROP TABLE IF EXISTS intermediate.int_sales_enriched CASCADE;

CREATE TABLE intermediate.int_sales_enriched AS
WITH sales_unpivoted AS (
    SELECT 
        CAST(datum AS DATE) as sale_date,
        'M01AB' as atc_code,
        CAST("M01AB" AS NUMERIC) as quantity
    FROM staging.stg_sales
    WHERE "M01AB" IS NOT NULL AND "M01AB" != '' AND CAST("M01AB" AS NUMERIC) > 0
    
    UNION ALL
    
    SELECT CAST(datum AS DATE), 'M01AE', CAST("M01AE" AS NUMERIC)
    FROM staging.stg_sales
    WHERE "M01AE" IS NOT NULL AND "M01AE" != '' AND CAST("M01AE" AS NUMERIC) > 0
    
    UNION ALL
    
    SELECT CAST(datum AS DATE), 'N02BA', CAST("N02BA" AS NUMERIC)
    FROM staging.stg_sales
    WHERE "N02BA" IS NOT NULL AND "N02BA" != '' AND CAST("N02BA" AS NUMERIC) > 0
    
    UNION ALL
    
    SELECT CAST(datum AS DATE), 'N02BE', CAST("N02BE" AS NUMERIC)
    FROM staging.stg_sales
    WHERE "N02BE" IS NOT NULL AND "N02BE" != '' AND CAST("N02BE" AS NUMERIC) > 0
    
    UNION ALL
    
    SELECT CAST(datum AS DATE), 'N05B', CAST("N05B" AS NUMERIC)
    FROM staging.stg_sales
    WHERE "N05B" IS NOT NULL AND "N05B" != '' AND CAST("N05B" AS NUMERIC) > 0
    
    UNION ALL
    
    SELECT CAST(datum AS DATE), 'N05C', CAST("N05C" AS NUMERIC)
    FROM staging.stg_sales
    WHERE "N05C" IS NOT NULL AND "N05C" != '' AND CAST("N05C" AS NUMERIC) > 0
    
    UNION ALL
    
    SELECT CAST(datum AS DATE), 'R03', CAST("R03" AS NUMERIC)
    FROM staging.stg_sales
    WHERE "R03" IS NOT NULL AND "R03" != '' AND CAST("R03" AS NUMERIC) > 0
    
    UNION ALL
    
    SELECT CAST(datum AS DATE), 'R06', CAST("R06" AS NUMERIC)
    FROM staging.stg_sales
    WHERE "R06" IS NOT NULL AND "R06" != '' AND CAST("R06" AS NUMERIC) > 0
)
SELECT 
    s.sale_date,
    s.atc_code,
    s.quantity,
    p.therapeutic_area,
    p.manufacturer,
    DATE_PART('year', s.sale_date)::INT as year,
    DATE_PART('month', s.sale_date)::INT as month,
    TO_CHAR(s.sale_date, 'YYYY-MM') as year_month,
    TO_CHAR(s.sale_date, 'Day') as day_of_week
FROM sales_unpivoted s
LEFT JOIN staging.stg_product_master p ON s.atc_code = p.atc_code;

CREATE INDEX idx_int_sales_date ON intermediate.int_sales_enriched(sale_date);
CREATE INDEX idx_int_sales_atc ON intermediate.int_sales_enriched(atc_code);
CREATE INDEX idx_int_sales_year_month ON intermediate.int_sales_enriched(year_month);

COMMENT ON TABLE intermediate.int_sales_enriched IS 'Sales data unpivoted by ATC category with product enrichment';
