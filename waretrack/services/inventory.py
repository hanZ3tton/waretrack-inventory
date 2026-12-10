from waretrack.algorithms.searching import linear_search
from waretrack.algorithms.sorting import merge_sort
from waretrack.exceptions import DuplicateProductError, ProductNotFoundError, ValidationError
from waretrack.repositories.database import database_session, get_connection
from waretrack.repositories.inventory import InventoryRepository
from waretrack.validators import validate_non_empty


class InventoryService:
    def __init__(self, connection_factory=get_connection):
        self.connection_factory = connection_factory

    # Validations Product
    @staticmethod
    def require_product(repository, sku, *, active=False):
        sku = validate_non_empty(sku, "SKU").upper()
        product = repository.find_product(sku)
        if product is None:
            raise ProductNotFoundError(f"Product {sku} not found.")
        if active and not product.is_active:
            raise ValidationError(f"Product {sku} is archived.")
        return product

    def add_product(self, product):
        with database_session(self.connection_factory, write=True) as connection:
            repository = InventoryRepository(connection)
            if repository.find_product(product.sku):
                raise DuplicateProductError(f"SKU {product.sku} already exists.")
            repository.save_product(product)

    def get_product(self, sku):
        with database_session(self.connection_factory) as connection:
            return self.require_product(InventoryRepository(connection), sku)

    def get_all_products(self, *, include_archived=False):
        with database_session(self.connection_factory) as connection:
            products = InventoryRepository(connection).find_all_products()
        return [p for p in products if include_archived or p.is_active]

    def update_product(self, sku, name, category, unit_price, minimum_stock):
        with database_session(self.connection_factory, write=True) as connection:
            repository = InventoryRepository(connection)
            product = self.require_product(repository, sku, active=True)
            product.update(name, category, unit_price, minimum_stock)
            repository.update_product(product)

    def archive_product(self, sku):
        with database_session(self.connection_factory, write=True) as connection:
            repository = InventoryRepository(connection)
            product = self.require_product(repository, sku, active=True)
            if repository.get_stock(product.sku):
                raise ValidationError("Dispatch remaining stock before archiving a product.")
            product.archive()
            repository.update_product(product)

    def search_products(self, keyword):
        return linear_search(self.get_all_products(), keyword)

    def sort_products(self, field="name"):
        keys = {"name": lambda p: p.name.casefold(), "sku": lambda p: p.sku,
                "price": lambda p: p.unit_price, "category": lambda p: p.category.casefold()}
        if field not in keys:
            raise ValidationError("Invalid sort field.")
        return merge_sort(self.get_all_products(), key=keys[field])

    def summary(self):
        with database_session(self.connection_factory) as connection:
            return InventoryRepository(connection).inventory_summary()

    def low_stock_products(self):
        return [row for row in self.summary() if row["total_stock"] <= row["minimum_stock"]]
