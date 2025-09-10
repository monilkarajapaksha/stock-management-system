"""
Stock Control System - Main Application

A modular inventory management system built using functional programming principles.
Console-based interface for managing inventory operations.

Author: Student Name
Course: Mechatronics - Functional Programming Assignment
Date: September 2025
"""

import os
import sys
from typing import Optional

# Add the modules directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.data_manager import initialize_data_files
from modules.inventory import (
    create_item, add_item_to_inventory, find_item_by_id, find_item_by_name,
    search_items, get_all_items, update_item, delete_item, validate_item_data
)
from modules.transactions import (
    process_purchase, process_sale, validate_transaction_data
)
from modules.reports import (
    print_inventory_report, print_low_stock_report, 
    print_transaction_history_report, print_category_report,
    print_financial_summary_report, export_inventory_to_csv,
    export_transactions_to_csv
)
from modules.utils import (
    safe_input, validate_positive_number, validate_positive_integer,
    confirm_action, format_currency, print_table
)


def clear_screen():
    """Clear the console screen."""
    os.system('cls' if os.name == 'nt' else 'clear')


def display_main_menu():
    """Display the main menu options."""
    print("\n" + "=" * 50)
    print("    STOCK CONTROL SYSTEM - MAIN MENU")
    print("=" * 50)
    print("1.  Add New Item")
    print("2.  Search Items")
    print("3.  View All Items")
    print("4.  Edit Item Details")
    print("5.  Delete Item")
    print("6.  Purchase Items (Stock In)")
    print("7.  Sell Items (Stock Out)")
    print("8.  View Reports")
    print("9.  Export Data")
    print("0.  Exit System")
    print("=" * 50)


def add_new_item():
    """Add a new item to inventory."""
    print("\n--- ADD NEW ITEM ---")
    
    name = safe_input("Enter item name: ", lambda x: x.strip() != "", "Name cannot be empty")
    
    # Check if item already exists
    if find_item_by_name(name):
        print(f"Error: Item '{name}' already exists in inventory.")
        return
    
    category = safe_input("Enter category: ", lambda x: x.strip() != "", "Category cannot be empty")
    
    price = safe_input(
        "Enter price: $", 
        validate_positive_number, 
        "Price must be a positive number"
    )
    
    quantity = safe_input(
        "Enter initial quantity [0]: ",
        lambda x: x == "" or validate_positive_integer(x),
        "Quantity must be a positive integer"
    )
    quantity = quantity if quantity else "0"
    
    min_stock = safe_input(
        "Enter minimum stock level [5]: ",
        lambda x: x == "" or validate_positive_integer(x),
        "Minimum stock must be a positive integer"
    )
    min_stock = min_stock if min_stock else "5"
    
    description = input("Enter description (optional): ").strip()
    
    # Validate all data
    is_valid, error_msg = validate_item_data(name, category, price, quantity, min_stock)
    if not is_valid:
        print(f"Error: {error_msg}")
        return
    
    # Create and add item
    item = create_item(name, category, float(price), int(quantity), description, int(min_stock))
    
    if add_item_to_inventory(item):
        print(f"✓ Successfully added '{name}' to inventory (ID: {item['id']})")
    else:
        print("✗ Failed to add item to inventory")


def search_items_interface():
    """Search for items by name or category."""
    print("\n--- SEARCH ITEMS ---")
    print("1. Search by name")
    print("2. Search by category")
    
    choice = safe_input("Enter choice (1-2): ", lambda x: x in ['1', '2'], "Please enter 1 or 2")
    
    if choice == '1':
        search_term = safe_input("Enter name to search: ", lambda x: x.strip() != "", "Search term cannot be empty")
        results = search_items(search_term, 'name')
        search_type = "name"
    else:
        search_term = safe_input("Enter category to search: ", lambda x: x.strip() != "", "Search term cannot be empty")
        results = search_items(search_term, 'category')
        search_type = "category"
    
    print(f"\nSearch Results for {search_type}: '{search_term}'")
    print("-" * 60)
    
    if results:
        display_items_table(results)
    else:
        print("No items found matching your search criteria.")


def display_items_table(items):
    """Display items in a formatted table."""
    if not items:
        print("No items to display.")
        return
    
    headers = ["ID", "Name", "Category", "Quantity", "Price", "Value", "Min Stock"]
    rows = []
    
    for item in items:
        value = item['quantity'] * item['price']
        rows.append([
            item['id'],
            item['name'][:20],  # Truncate long names
            item['category'][:15],
            str(item['quantity']),
            format_currency(item['price']),
            format_currency(value),
            str(item['min_stock'])
        ])
    
    print_table(headers, rows)


def view_all_items():
    """Display all items in inventory."""
    print("\n--- ALL INVENTORY ITEMS ---")
    items = get_all_items()
    
    if items:
        display_items_table(items)
        print(f"\nTotal items: {len(items)}")
    else:
        print("No items in inventory.")


def edit_item_details():
    """Edit details of an existing item."""
    print("\n--- EDIT ITEM DETAILS ---")
    
    item_id = safe_input("Enter item ID: ", lambda x: x.strip() != "", "Item ID cannot be empty")
    
    item = find_item_by_id(item_id)
    if not item:
        print("Item not found.")
        return
    
    print(f"\nCurrent details for '{item['name']}':")
    print(f"Name: {item['name']}")
    print(f"Category: {item['category']}")
    print(f"Price: {format_currency(item['price'])}")
    print(f"Quantity: {item['quantity']}")
    print(f"Min Stock: {item['min_stock']}")
    print(f"Description: {item.get('description', 'N/A')}")
    
    print("\nWhat would you like to edit?")
    print("1. Name")
    print("2. Category")
    print("3. Price")
    print("4. Minimum Stock Level")
    print("5. Description")
    
    choice = safe_input("Enter choice (1-5): ", lambda x: x in ['1', '2', '3', '4', '5'], "Please enter 1-5")
    
    updates = {}
    
    if choice == '1':
        new_name = safe_input("Enter new name: ", lambda x: x.strip() != "", "Name cannot be empty")
        # Check if name already exists (excluding current item)
        existing = find_item_by_name(new_name)
        if existing and existing['id'] != item_id:
            print("Error: An item with this name already exists.")
            return
        updates['name'] = new_name
    
    elif choice == '2':
        new_category = safe_input("Enter new category: ", lambda x: x.strip() != "", "Category cannot be empty")
        updates['category'] = new_category
    
    elif choice == '3':
        new_price = safe_input("Enter new price: $", validate_positive_number, "Price must be a positive number")
        updates['price'] = float(new_price)
    
    elif choice == '4':
        new_min_stock = safe_input("Enter new minimum stock level: ", validate_positive_integer, "Must be a positive integer")
        updates['min_stock'] = int(new_min_stock)
    
    elif choice == '5':
        new_description = input("Enter new description: ").strip()
        updates['description'] = new_description
    
    if confirm_action("Save changes?"):
        if update_item(item_id, updates):
            print("✓ Item updated successfully.")
        else:
            print("✗ Failed to update item.")


def delete_item_interface():
    """Delete an item from inventory."""
    print("\n--- DELETE ITEM ---")
    
    item_id = safe_input("Enter item ID: ", lambda x: x.strip() != "", "Item ID cannot be empty")
    
    item = find_item_by_id(item_id)
    if not item:
        print("Item not found.")
        return
    
    print(f"\nItem to delete:")
    print(f"ID: {item['id']}")
    print(f"Name: {item['name']}")
    print(f"Category: {item['category']}")
    print(f"Current Quantity: {item['quantity']}")
    
    if confirm_action("Are you sure you want to delete this item?"):
        if delete_item(item_id):
            print("✓ Item deleted successfully.")
        else:
            print("✗ Failed to delete item.")


def purchase_items():
    """Process purchase transaction (stock in)."""
    print("\n--- PURCHASE ITEMS (STOCK IN) ---")
    
    item_id = safe_input("Enter item ID: ", lambda x: x.strip() != "", "Item ID cannot be empty")
    
    item = find_item_by_id(item_id)
    if not item:
        print("Item not found.")
        return
    
    print(f"\nItem: {item['name']} (Current stock: {item['quantity']})")
    
    quantity = safe_input("Enter quantity to purchase: ", validate_positive_integer, "Quantity must be a positive integer")
    unit_price = safe_input("Enter unit price: $", validate_positive_number, "Price must be a positive number")
    notes = input("Enter notes (optional): ").strip()
    
    # Validate transaction data
    is_valid, error_msg = validate_transaction_data(quantity, unit_price)
    if not is_valid:
        print(f"Error: {error_msg}")
        return
    
    total_cost = int(quantity) * float(unit_price)
    print(f"\nTransaction Summary:")
    print(f"Item: {item['name']}")
    print(f"Quantity: {quantity}")
    print(f"Unit Price: {format_currency(float(unit_price))}")
    print(f"Total Cost: {format_currency(total_cost)}")
    
    if confirm_action("Process this purchase?"):
        success, message = process_purchase(item_id, int(quantity), float(unit_price), notes)
        if success:
            print(f"✓ {message}")
        else:
            print(f"✗ {message}")


def sell_items():
    """Process sale transaction (stock out)."""
    print("\n--- SELL ITEMS (STOCK OUT) ---")
    
    item_id = safe_input("Enter item ID: ", lambda x: x.strip() != "", "Item ID cannot be empty")
    
    item = find_item_by_id(item_id)
    if not item:
        print("Item not found.")
        return
    
    print(f"\nItem: {item['name']} (Available stock: {item['quantity']})")
    
    if item['quantity'] == 0:
        print("Error: No stock available for this item.")
        return
    
    quantity = safe_input("Enter quantity to sell: ", validate_positive_integer, "Quantity must be a positive integer")
    unit_price = safe_input("Enter unit price: $", validate_positive_number, "Price must be a positive number")
    notes = input("Enter notes (optional): ").strip()
    
    # Validate transaction data
    is_valid, error_msg = validate_transaction_data(quantity, unit_price)
    if not is_valid:
        print(f"Error: {error_msg}")
        return
    
    if int(quantity) > item['quantity']:
        print(f"Error: Insufficient stock. Available: {item['quantity']}, Requested: {quantity}")
        return
    
    total_revenue = int(quantity) * float(unit_price)
    print(f"\nTransaction Summary:")
    print(f"Item: {item['name']}")
    print(f"Quantity: {quantity}")
    print(f"Unit Price: {format_currency(float(unit_price))}")
    print(f"Total Revenue: {format_currency(total_revenue)}")
    
    if confirm_action("Process this sale?"):
        success, message = process_sale(item_id, int(quantity), float(unit_price), notes)
        if success:
            print(f"✓ {message}")
        else:
            print(f"✗ {message}")


def view_reports():
    """Display reports menu and handle report generation."""
    print("\n--- REPORTS MENU ---")
    print("1. Current Inventory Report")
    print("2. Low Stock Alert Report")
    print("3. Transaction History Report")
    print("4. Category Report")
    print("5. Financial Summary Report")
    print("6. Item Transaction History")
    
    choice = safe_input("Enter choice (1-6): ", lambda x: x in ['1', '2', '3', '4', '5', '6'], "Please enter 1-6")
    
    if choice == '1':
        print_inventory_report()
    elif choice == '2':
        print_low_stock_report()
    elif choice == '3':
        print_transaction_history_report()
    elif choice == '4':
        print_category_report()
    elif choice == '5':
        print_financial_summary_report()
    elif choice == '6':
        item_id = safe_input("Enter item ID: ", lambda x: x.strip() != "", "Item ID cannot be empty")
        if find_item_by_id(item_id):
            print_transaction_history_report(item_id)
        else:
            print("Item not found.")


def export_data():
    """Export data to CSV files."""
    print("\n--- EXPORT DATA ---")
    print("1. Export Inventory to CSV")
    print("2. Export Transactions to CSV")
    print("3. Export Both")
    
    choice = safe_input("Enter choice (1-3): ", lambda x: x in ['1', '2', '3'], "Please enter 1-3")
    
    if choice in ['1', '3']:
        if export_inventory_to_csv():
            print("✓ Inventory data exported to inventory_export.csv")
        else:
            print("✗ Failed to export inventory data")
    
    if choice in ['2', '3']:
        if export_transactions_to_csv():
            print("✓ Transaction data exported to transactions_export.csv")
        else:
            print("✗ Failed to export transaction data")


def main():
    """Main application loop."""
    # Initialize data files
    initialize_data_files()
    
    print("Welcome to the Stock Control System!")
    print("Developed using Functional Programming Principles")
    
    while True:
        try:
            display_main_menu()
            choice = safe_input("Enter your choice (0-9): ", lambda x: x in [str(i) for i in range(10)], "Please enter a number between 0-9")
            
            if choice == '0':
                if confirm_action("Are you sure you want to exit?"):
                    print("Thank you for using the Stock Control System!")
                    break
            elif choice == '1':
                add_new_item()
            elif choice == '2':
                search_items_interface()
            elif choice == '3':
                view_all_items()
            elif choice == '4':
                edit_item_details()
            elif choice == '5':
                delete_item_interface()
            elif choice == '6':
                purchase_items()
            elif choice == '7':
                sell_items()
            elif choice == '8':
                view_reports()
            elif choice == '9':
                export_data()
            
            # Wait for user to continue
            if choice != '0':
                input("\nPress Enter to continue...")
                
        except KeyboardInterrupt:
            print("\n\nExiting... Thank you for using the Stock Control System!")
            break
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            print("Please try again.")
            input("Press Enter to continue...")


if __name__ == "__main__":
    main()
