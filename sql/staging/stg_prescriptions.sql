-- Staging: Prescriptions
-- Cleaned prescription data

DROP TABLE IF EXISTS staging.stg_prescriptions CASCADE;

CREATE TABLE staging.stg_prescriptions (
    prescription_id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL,
    region VARCHAR(50) NOT NULL,
    month DATE NOT NULL,
    prescription_count INTEGER NOT NULL CHECK (prescription_count >= 0),
    prescriber_type VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_stg_prescriptions_product ON staging.stg_prescriptions(product_id);
CREATE INDEX idx_stg_prescriptions_region ON staging.stg_prescriptions(region);
CREATE INDEX idx_stg_prescriptions_month ON staging.stg_prescriptions(month);

COMMENT ON TABLE staging.stg_prescriptions IS 'Prescription data by product, region, and month';
