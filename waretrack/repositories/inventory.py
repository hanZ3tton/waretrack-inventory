from datetime import datetime

from waretrack.models.batch import InventoryBatch
from waretrack.models.location import WarehouseLocation
from waretrack.models.product import Product


class InventoryRepository:
    """SQL only. The service owns the transaction and supplies its connection."""

    def __init__(self, connection):
        self.connection = connection

    def save_product(self, product):
        self.connection.execute(
            "INSERT INTO products VALUES (?, ?, ?, ?, ?, ?)",
            (product.sku, product.name, product.category, product.unit_price,
             product.minimum_stock, int(product.is_active)),
        )

    @staticmethod
    def _product(row):
        if row is None:
            return None
        return Product(row["sku"], row["name"], row["category"], row["unit_price"],
                       row["minimum_stock"], is_active=bool(row["is_active"]))

    def find_product(self, sku):
        return self._product(self.connection.execute(
            "SELECT * FROM products WHERE sku = ?", (sku,)).fetchone())

    def find_all_products(self):
        return [self._product(row) for row in self.connection.execute("SELECT * FROM products")]

    def update_product(self, product):
        self.connection.execute(
            "UPDATE products SET name=?, category=?, unit_price=?, minimum_stock=?, is_active=? WHERE sku=?",
            (product.name, product.category, product.unit_price, product.minimum_stock,
             int(product.is_active), product.sku),
        )

    def save_location(self, location):
        self.connection.execute("INSERT INTO locations VALUES (?, ?, ?)",
                                (location.location_id, location.name, location.capacity))

    def find_location(self, location_id):
        row = self.connection.execute("SELECT * FROM locations WHERE location_id=?",
                                      (location_id,)).fetchone()
        return WarehouseLocation(**dict(row)) if row else None

    def location_used(self, location_id):
        return self.connection.execute(
            "SELECT COALESCE(SUM(quantity),0) FROM batches WHERE location_id=?",
            (location_id,)).fetchone()[0]

    def location_summary(self):
        return [dict(row) for row in self.connection.execute("""
            SELECT l.*, COALESCE(SUM(b.quantity), 0) AS used
            FROM locations l LEFT JOIN batches b ON l.location_id=b.location_id
            GROUP BY l.location_id ORDER BY l.location_id
        """)]

    def save_batch(self, batch):
        self.connection.execute("INSERT INTO batches VALUES (?, ?, ?, ?, ?)",
                                (batch.batch_id, batch.product_sku, batch.location_id,
                                 batch.quantity, batch.received_at.isoformat(timespec="microseconds")))

    def find_batches(self, sku):
        rows = self.connection.execute("""
            SELECT * FROM batches WHERE product_sku=?
            ORDER BY received_at, rowid
        """, (sku,))
        return [InventoryBatch(row["product_sku"], row["quantity"], row["location_id"],
                               batch_id=row["batch_id"],
                               received_at=datetime.fromisoformat(row["received_at"])) for row in rows]

    def update_batch_quantity(self, batch):
        self.connection.execute("UPDATE batches SET quantity=? WHERE batch_id=?",
                                (batch.quantity, batch.batch_id))

    def save_transaction(self, transaction):
        self.connection.execute("INSERT INTO transactions VALUES (?, ?, ?, ?, ?, ?)",
                                (transaction.transaction_id, transaction.product_sku,
                                 transaction.movement_type, transaction.quantity,
                                 transaction.reference, transaction.created_at.isoformat(timespec="microseconds")))

    def save_allocation(self, transaction_id, batch_id, quantity):
        self.connection.execute("INSERT INTO stock_allocations VALUES (?, ?, ?)",
                                (transaction_id, batch_id, quantity))

    def get_stock(self, sku):
        return self.connection.execute("SELECT COALESCE(SUM(quantity),0) FROM batches WHERE product_sku=?",
                                       (sku,)).fetchone()[0]

    def find_transactions(self):
        return [dict(row) for row in self.connection.execute(
            "SELECT * FROM transactions ORDER BY created_at DESC, rowid DESC")]

    def find_allocations(self, transaction_id):
        return [dict(row) for row in self.connection.execute("""
            SELECT a.*, b.location_id, b.received_at FROM stock_allocations a
            JOIN batches b ON a.batch_id=b.batch_id WHERE a.transaction_id=?
            ORDER BY b.received_at, b.rowid
        """, (transaction_id,))]

    def inventory_summary(self):
        return [dict(row) for row in self.connection.execute("""
            SELECT p.*, COALESCE(SUM(b.quantity),0) AS total_stock
            FROM products p LEFT JOIN batches b ON p.sku=b.product_sku
            WHERE p.is_active=1 GROUP BY p.sku ORDER BY p.sku
        """)]
