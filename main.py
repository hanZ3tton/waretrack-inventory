from rich.console import Console
from waretrack.repositories.database import initialize_database
from waretrack.ui.menu import show_main_menu, show_product_menu
# Load Inv
from waretrack.services.inventory import InventoryService

console = Console()

def main():
    # Init
    inventory = InventoryService()
    try:
        initialize_database()
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        return

    while True:
        choice = show_main_menu()
        if choice == "1":
            console.print("Dashboard")
        elif choice == "2":
            # Pass inventory to product menu
            show_product_menu(inventory)
        elif choice == "0":
            break
    
if __name__ == "__main__":
    main()
