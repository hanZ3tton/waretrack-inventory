from waretrack.validators import validate_non_empty, validate_non_negative_integer, validate_positive_integer

class Product:
    """Model for a product in the warehouse"""

    def __init__(
        self,
        sku: str,
        name: str,
        category: str,
        unit_price: int,
        minimum_stock: int
    ):
        self._sku = validate_non_empty(sku, "SKU")
        self.name = validate_non_empty(name, "Name")
        self.category = validate_non_empty(category, "Category")
        self.unit_price = validate_non_negative_integer(unit_price)
        self.minimum_stock = validate_non_negative_integer(minimum_stock)
        self.is_active = True

    @property
    def sku(self) -> str:
        return self._sku
    
    def is_low_stock(self, quantity: int) -> bool:
        return quantity < self.minimum_stock

    def archive(self) -> None:
        self.is_active = False

    def __str__(self) -> str:
        return f"{self.sku} - {self.name}"   