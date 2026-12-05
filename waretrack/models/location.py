from waretrack.validators import validate_non_empty, validate_non_negative_integer, validate_positive_integer

class WarehouseLocation:
    """Model for a location in the warehouse"""

    def __init__(
        self,
        location_id: str,
        name: str,
        capacity: int,
    ):
        self._location_id = validate_non_empty(location_id, "Location ID")
        self.name = validate_non_empty(name, "Name")
        self.capacity = validate_positive_integer(capacity)

    @property
    def location_id(self) -> str:
        return self._location_id

    def can_store(
        self,
        current_quantity: int,
        incoming_quantity: int,
    ) -> bool :
        current_quantity = validate_non_negative_integer(current_quantity)
        incoming_quantity = validate_positive_integer(incoming_quantity)
        return current_quantity + incoming_quantity  <= self.capacity  