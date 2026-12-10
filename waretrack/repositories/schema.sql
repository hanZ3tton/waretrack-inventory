CREATE TABLE IF NOT EXISTS products (
    sku TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    unit_price INTEGER NOT NULL CHECK (unit_price >= 0),
    minimum_stock INTEGER NOT NULL CHECK (minimum_stock >= 0),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);
CREATE TABLE IF NOT EXISTS locations (
    location_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity > 0)
);
CREATE TABLE IF NOT EXISTS batches (
    batch_id TEXT PRIMARY KEY,
    product_sku TEXT NOT NULL REFERENCES products(sku),
    location_id TEXT NOT NULL REFERENCES locations(location_id),
    quantity INTEGER NOT NULL CHECK (quantity >= 0),
    received_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id TEXT PRIMARY KEY,
    product_sku TEXT NOT NULL REFERENCES products(sku),
    type TEXT NOT NULL CHECK (type IN ('IN', 'OUT')),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    reference TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS stock_allocations (
    transaction_id TEXT NOT NULL REFERENCES transactions(transaction_id),
    batch_id TEXT NOT NULL REFERENCES batches(batch_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (transaction_id, batch_id)
);
CREATE INDEX IF NOT EXISTS idx_batches_product ON batches(product_sku, received_at);
CREATE INDEX IF NOT EXISTS idx_batches_location ON batches(location_id);
CREATE INDEX IF NOT EXISTS idx_transactions_product ON transactions(product_sku, created_at);
