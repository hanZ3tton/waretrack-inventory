from waretrack.validators import validate_non_empty, validate_non_negative_integer


class Product:
    """Represent a registered product. Prices are integer rupiah."""

    def __init__(self, sku: str, name: str, category: str, unit_price: int,
                 minimum_stock: int = 10, *, is_active: bool = True):
        self._sku = validate_non_empty(sku, "SKU").upper()
        self.update(name, category, unit_price, minimum_stock)
        self.is_active = is_active

    @property
    def sku(self) -> str:
        return self._sku

    def update(self, name, category, unit_price, minimum_stock):
        # Validate every field before modifying any attributes.
        name = validate_non_empty(name, "Name")
        category = validate_non_empty(category, "Category")
        unit_price = validate_non_negative_integer(unit_price)
        minimum_stock = validate_non_negative_integer(minimum_stock)
        self.name, self.category = name, category
        self.unit_price, self.minimum_stock = unit_price, minimum_stock

    def is_low_stock(self, quantity: int) -> bool:
        return quantity <= self.minimum_stock

    def archive(self):
        self.is_active = False

    def __str__(self):
        return f"{self.sku} - {self.name}"
