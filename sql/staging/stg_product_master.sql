-- Staging: Product Master
-- Reference table for pharma products

DROP TABLE IF EXISTS staging.stg_product_master CASCADE;

CREATE TABLE staging.stg_product_master (
    product_id INTEGER PRIMARY KEY,
    drug_name VARCHAR(200) NOT NULL,
    atc_code VARCHAR(20) NOT NULL,
    therapeutic_area VARCHAR(200),
    manufacturer VARCHAR(200),
    launch_date DATE,
    unit_price NUMERIC CHECK (unit_price >= 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_stg_products_atc ON staging.stg_product_master(atc_code);

COMMENT ON TABLE staging.stg_product_master IS 'Master reference table for pharmaceutical products';
