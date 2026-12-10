from waretrack.models.product import Product


def linear_search(products: list[Product], keyword: str) -> list[Product]:
    """Search SKU, name and category by a case-insensitive substring."""
    results = []
    keyword = keyword.strip().casefold()
    for product in products:
        if any(keyword in field.casefold() for field in (product.sku, product.name, product.category)):
            results.append(product)
    return results
