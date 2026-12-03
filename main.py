from rich.console import Console
from waretrack.models.product import Product
from waretrack.models.transaction import StockIn, StockOut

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

    transactions = [
        StockIn(product_sku="1234567", quantity=10),
        StockOut(product_sku="1234567", quantity=5),
        StockIn(product_sku="1234567", quantity=20)
    ] 

    for transaction in transactions:
        print(transaction.stock_change())

if __name__ == "__main__":
    main()
