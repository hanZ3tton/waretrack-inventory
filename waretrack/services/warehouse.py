from waretrack.algorithms.fifo import allocate_fifo
from waretrack.exceptions import ValidationError
from waretrack.models.batch import InventoryBatch
from waretrack.models.transaction import StockIn, StockOut
from waretrack.repositories.database import database_session, get_connection
from waretrack.repositories.inventory import InventoryRepository
from waretrack.services.inventory import InventoryService
from waretrack.validators import validate_non_empty, validate_positive_integer


class WarehouseService:
    def __init__(self, inventory: InventoryService | None = None, connection_factory=get_connection):
        self.inventory = inventory if inventory is not None else InventoryService(connection_factory)
        self.connection_factory = self.inventory.connection_factory

    def add_location(self, location):
        with database_session(self.connection_factory, write=True) as connection:
            repository = InventoryRepository(connection)
            if repository.find_location(location.location_id):
                raise ValidationError("Location already exists.")
            repository.save_location(location)

    def get_locations(self):
        with database_session(self.connection_factory) as connection:
            return InventoryRepository(connection).location_summary()

    def stock_in(self, sku, quantity, supplier, location_id):
        validate_positive_integer(quantity)
        supplier = validate_non_empty(supplier, "Supplier")
        location_id = validate_non_empty(location_id, "Location ID").upper()
        with database_session(self.connection_factory, write=True) as connection:
            repository = InventoryRepository(connection)
            product = self.inventory.require_product(repository, sku, active=True)
            location = repository.find_location(location_id)
            if location is None:
                raise ValidationError(f"Location {location_id} not found.")
            if not location.can_store(repository.location_used(location_id), quantity):
                raise ValidationError("Location capacity exceeded.")
            batch = InventoryBatch(product.sku, quantity, location_id)
            transaction = StockIn(product.sku, quantity, supplier)
            repository.save_batch(batch)
            repository.save_transaction(transaction)
            repository.save_allocation(transaction.transaction_id, batch.batch_id, quantity)
            return transaction

    def preview_stock_out(self, sku, quantity):
        with database_session(self.connection_factory) as connection:
            repository = InventoryRepository(connection)
            product = self.inventory.require_product(repository, sku, active=True)
            batches = repository.find_batches(product.sku)
            by_id = {batch.batch_id: batch for batch in batches}
            return [{"batch_id": batch_id, "location_id": by_id[batch_id].location_id,
                     "before": by_id[batch_id].quantity, "quantity": amount,
                     "after": by_id[batch_id].quantity - amount}
                    for batch_id, amount in allocate_fifo(batches, quantity)]

    def stock_out(self, sku, quantity, destination):
        validate_positive_integer(quantity)
        destination = validate_non_empty(destination, "Destination")
        # Read, allocate, deduct, and record using one locked SQLite transaction.
        with database_session(self.connection_factory, write=True) as connection:
            repository = InventoryRepository(connection)
            product = self.inventory.require_product(repository, sku, active=True)
            batches = repository.find_batches(product.sku)
            allocations = allocate_fifo(batches, quantity)
            by_id = {batch.batch_id: batch for batch in batches}
            transaction = StockOut(product.sku, quantity, destination)
            repository.save_transaction(transaction)
            for batch_id, amount in allocations:
                batch = by_id[batch_id]
                batch.deduct(amount)
                repository.update_batch_quantity(batch)
                repository.save_allocation(transaction.transaction_id, batch_id, amount)
            return transaction

    def get_stock(self, sku):
        with database_session(self.connection_factory) as connection:
            repository = InventoryRepository(connection)
            product = self.inventory.require_product(repository, sku)
            return repository.get_stock(product.sku)

    def get_batches(self, sku):
        with database_session(self.connection_factory) as connection:
            repository = InventoryRepository(connection)
            product = self.inventory.require_product(repository, sku)
            return repository.find_batches(product.sku)

    def get_transactions(self):
        with database_session(self.connection_factory) as connection:
            return InventoryRepository(connection).find_transactions()

    def get_allocations(self, transaction_id):
        with database_session(self.connection_factory) as connection:
            return InventoryRepository(connection).find_allocations(transaction_id)

    def get_low_stock_products(self):
        return self.inventory.low_stock_products()
