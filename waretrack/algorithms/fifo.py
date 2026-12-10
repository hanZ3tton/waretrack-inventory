from collections import deque

from waretrack.exceptions import InsufficientStockError, ValidationError
from waretrack.models.batch import InventoryBatch
from waretrack.validators import validate_positive_integer


def allocate_fifo(batches: list[InventoryBatch], requested_quantity: int) -> list[tuple[str, int]]:
    """Plan oldest-first allocation without mutating batches; O(n log n)."""
    validate_positive_integer(requested_quantity)
    if len({batch.product_sku for batch in batches}) > 1:
        raise ValidationError("FIFO must receive batches of one product only.")
    if len({batch.batch_id for batch in batches}) != len(batches):
        raise ValidationError("Duplicate batch in FIFO input.")
    if requested_quantity > sum(batch.quantity for batch in batches):
        raise InsufficientStockError("Requested quantity exceeds available stock.")
    # The service supplies batches in receipt order; stable sorting preserves that order on ties.
    queue = deque(sorted(batches, key=lambda batch: batch.received_at))
    allocations = []
    remaining = requested_quantity
    while remaining and queue:
        batch = queue.popleft()
        allocated = min(batch.quantity, remaining)
        if allocated:
            allocations.append((batch.batch_id, allocated))
            remaining -= allocated
    return allocations
