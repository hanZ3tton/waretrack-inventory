from rich.panel import Panel
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.console import Console
from rich.text import Text
from rich.table import Table

from waretrack.models.product import Product
console = Console()

def choose(title, options):
    console.print(Panel(title, border_style="cyan"))
    for key, label in options.items():
        console.print(f"[{key}] {label}", markup=True)

    return Prompt.ask("Select an option: ", choices=list(options))

def show_main_menu():
    return choose("Waretrack - Warehouse Management System v.0.0.1", {
        "1": "Dashboard",
        "2": "Product Management",
        "0": "Exit"
    })

def show_product_menu(inventory):
    while True:
        choice = choose("Product Management", {
            "1": "List Products",
            "2": "Add Product",
            "3": "Update Product",
            "4": "Search Product",
            "5": "Sort Product",
            "6": "Archive Poduct",
            "0": "Back"
        })

        if choice == "1":
            products = inventory.get_all_products(include_archived=True)
            show_products(products)
        # Add Product
        elif choice == "2":
            product = Product(Prompt.ask("SKU"), Prompt.ask("Name"), Prompt.ask("Category"),
                              IntPrompt.ask("Unit price (Rp)"), IntPrompt.ask("Minimum stock", default=10))
            inventory.add_product(product)
            console.print("Product added.", style="green")
        elif choice == "0":
            return

def display_table(title, columns, rows):
    table = Table(title=title)
    for column in columns:
        table.add_column(column)
    for row in rows:
        table.add_row(*(value if isinstance(value, str) else str(value) for value in row))
    console.print(table)

def show_products(products):
    display_table(
        "Products",
        ["SKU", "Name", "Category", "Price (Rp)", "Minimum", "Active"],
        [
            (
                p.sku,
                p.name,
                p.category,
                f"{p.unit_price:,}",
                p.minimum_stock,
                p.is_active,
            )
            for p in products
        ],
)