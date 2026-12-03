class WarehouseError(Exception):
    """Base Exception for all warehouse errors"""

class ValidationError(Exception):
    """Exception raised for validation errors"""

class DuplicateProductError(Exception):
    """Exception raised for duplicate product errors"""

class ProductNotFoundError(Exception):
    """Exception raised for product not found errors"""

class InsufficientStockError(Exception):
    """Exception raised for insufficient stock errors"""