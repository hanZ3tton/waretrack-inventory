from datetime import datetime, timezone
from uuid import uuid4

from waretrack.exceptions import InsufficientStockError
from waretrack.validators import validate_positive_integer

class InventoryBatch:
    """Model for an inventory batch in warehouse"""

    def __init__(
        self,
        product_sku: int,
        quantity: int,
    ):
        self.bacth_id = uuid4()
        self.product_sku = product_sku
        self.received_at = datetime.now(timezone.utc)
        self._quantity = validate_positive_integer

    @property
    def quantity(self) -> int:
        return self._quantity

    def deduct(self, quantity: int ):
        validate_positive_integer(quantity)

        if quantity > self._quantity:
            raise InsufficientStockError(f"Insufficient stock for batch {self.batch_id}")

        self._quantity -= quantity

