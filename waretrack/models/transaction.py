from abc import ABC, abstractmethod
from datetime import datetime, timezone
from uuid import uuid4

from waretrack.validators import validate_positive_integer


class Transaction(ABC):

    def __init__(self, product_sku: str, quantity: int):
        self.transaction_id = str(uuid4())
        self.product_sku = product_sku
        self.quantity = validate_positive_integer(quantity)
        self.created_at = datetime.now(timezone.utc)

    @abstractmethod
    def stock_change(self) -> int:
        pass


class StockIn(Transaction):

    def stock_change(self) -> int:
        return self.quantity


class StockOut(Transaction):

    def stock_change(self) -> int:
        return -self.quantity