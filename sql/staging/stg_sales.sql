-- Staging: Sales
-- 1:1 with raw sales data from Kaggle, typed and cleaned

DROP TABLE IF EXISTS staging.stg_sales CASCADE;

CREATE TABLE staging.stg_sales (
    datum DATE NOT NULL,
    m01ab NUMERIC,
    m01ae NUMERIC,
    n02ba NUMERIC,
    n02be NUMERIC,
    n05b NUMERIC,
    n05c NUMERIC,
    r03 NUMERIC,
    r06 NUMERIC,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE staging.stg_sales IS 'Daily pharma sales by ATC category from Kaggle dataset';
