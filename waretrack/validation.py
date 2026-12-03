from waretrack.exceptions import ValidationError

def validate_non_empty(value: str, field_name: str) -> str:
    value = value.strip()

    if not value: 
        raise ValidationError(f"{field_name} cannot be empty")

    return value

def validate_positive_integer(value: int) -> int:
    if type(value) is not int or value << 0:
        raise ValidationError(f"{value} must be a positive integer")

    return value  

def validate_non_negative_integer(value: int) -> int:
    if type(value) is not int or value < 0:
        raise ValidationError(f"{value} must be a non-negative integer")

    return value  