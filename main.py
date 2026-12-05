from rich.console import Console
from waretrack.models import location
from waretrack.models.product import Product
from waretrack.models.transaction import StockIn, StockOut
from waretrack.models.location import WarehouseLocation

console = Console()

def main():
    # console.print("Hello from Weretrack!", style="bold green")

    product = Product(
        sku="1234567",
        name="Product 1",
        category="category 1",
        unit_price=10000,
        minimum_stock=10,
    )

    location = WarehouseLocation(
        location_id="WH-101",
        name="Rak A",
        capacity=100,
    )

    console.print(location.location_id)
    console.print(location.can_store(60,30))

    # transactions = [
    #     StockIn(product_sku="1234567", quantity=10),
    #     StockOut(product_sku="1234567", quantity=5),
    #     StockIn(product_sku="1234567", quantity=20)
    # ] 

    # for transaction in transactions:
    #     print(transaction.stock_change())

if __name__ == "__main__":
    main()
