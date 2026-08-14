-- Staging: Inventory
-- Warehouse stock levels

DROP TABLE IF EXISTS staging.stg_inventory CASCADE;

CREATE TABLE staging.stg_inventory (
    inventory_id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL,
    warehouse VARCHAR(100) NOT NULL,
    snapshot_date DATE NOT NULL,
    stock_level INTEGER NOT NULL CHECK (stock_level >= 0),
    reorder_point INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_stg_inventory_product ON staging.stg_inventory(product_id);
CREATE INDEX idx_stg_inventory_date ON staging.stg_inventory(snapshot_date);

COMMENT ON TABLE staging.stg_inventory IS 'Weekly inventory snapshots by product and warehouse';
