"""
Inventory Management Module

Contains functions for managing inventory items.
Implements functional programming principles with pure functions where possible.
"""

from typing import Dict, List, Optional, Tuple
from .utils import (
    generate_item_id, get_current_timestamp, validate_positive_number,
    validate_non_negative_number, filter_by_key, search_by_key, sort_by_key
)
from .data_manager import load_inventory, save_inventory


def create_item(name: str, category: str, price: float, quantity: int = 0, 
                description: str = "", min_stock: int = 5) -> Dict:
    """
    Create a new inventory item.
    
    Args:
        name: Item name
        category: Item category
        price: Item price
        quantity: Initial quantity
        description: Item description
        min_stock: Minimum stock level for alerts
    
    Returns:
        Dictionary representing the item
    """
    return {
        'id': generate_item_id(),
        'name': name.strip(),
        'category': category.strip(),
        'price': float(price),
        'quantity': int(quantity),
        'description': description.strip(),
        'min_stock': int(min_stock),
        'created_at': get_current_timestamp(),
        'updated_at': get_current_timestamp()
    }


def validate_item_data(name: str, category: str, price: str, quantity: str = "0", 
                      min_stock: str = "5") -> Tuple[bool, str]:
    """
    Validate item data.
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not name.strip():
        return False, "Item name cannot be empty"
    
    if not category.strip():
        return False, "Category cannot be empty"
    
    if not validate_positive_number(price):
        return False, "Price must be a positive number"
    
    if not validate_non_negative_number(quantity):
        return False, "Quantity must be a non-negative number"
    
    if not validate_non_negative_number(min_stock):
        return False, "Minimum stock must be a non-negative number"
    
    return True, ""


def add_item_to_inventory(item: Dict) -> bool:
    """
    Add an item to the inventory.
    
    Args:
        item: Item dictionary
    
    Returns:
        True if successful, False otherwise
    """
    inventory = load_inventory()
    
    # Check if item with same name already exists
    existing_items = search_by_key(inventory, 'name', item['name'])
    if existing_items:
        return False
    
    inventory.append(item)
    return save_inventory(inventory)


def find_item_by_id(item_id: str) -> Optional[Dict]:
    """
    Find an item by its ID.
    
    Args:
        item_id: Item ID to search for
    
    Returns:
        Item dictionary if found, None otherwise
    """
    inventory = load_inventory()
    items = filter_by_key(inventory, 'id', item_id)
    return items[0] if items else None


def find_item_by_name(name: str) -> Optional[Dict]:
    """
    Find an item by its exact name.
    
    Args:
        name: Item name to search for
    
    Returns:
        Item dictionary if found, None otherwise
    """
    inventory = load_inventory()
    items = filter_by_key(inventory, 'name', name.strip())
    return items[0] if items else None


def search_items(search_term: str, search_field: str = 'name') -> List[Dict]:
    """
    Search items by name or category.
    
    Args:
        search_term: Term to search for
        search_field: Field to search in ('name' or 'category')
    
    Returns:
        List of matching items
    """
    inventory = load_inventory()
    return search_by_key(inventory, search_field, search_term)


def get_all_items(sort_by: str = 'name') -> List[Dict]:
    """
    Get all inventory items.
    
    Args:
        sort_by: Field to sort by
    
    Returns:
        List of all items
    """
    inventory = load_inventory()
    return sort_by_key(inventory, sort_by)


def get_items_by_category(category: str) -> List[Dict]:
    """
    Get all items in a specific category.
    
    Args:
        category: Category to filter by
    
    Returns:
        List of items in the category
    """
    inventory = load_inventory()
    return filter_by_key(inventory, 'category', category.strip())


def update_item(item_id: str, updates: Dict) -> bool:
    """
    Update an item's information.
    
    Args:
        item_id: ID of item to update
        updates: Dictionary of fields to update
    
    Returns:
        True if successful, False otherwise
    """
    inventory = load_inventory()
    
    for i, item in enumerate(inventory):
        if item['id'] == item_id:
            # Update specified fields
            for key, value in updates.items():
                if key in item and key != 'id':  # Don't allow ID changes
                    item[key] = value
            
            item['updated_at'] = get_current_timestamp()
            inventory[i] = item
            return save_inventory(inventory)
    
    return False


def update_item_quantity(item_id: str, new_quantity: int) -> bool:
    """
    Update an item's quantity.
    
    Args:
        item_id: ID of item to update
        new_quantity: New quantity value
    
    Returns:
        True if successful, False otherwise
    """
    return update_item(item_id, {'quantity': int(new_quantity)})


def delete_item(item_id: str) -> bool:
    """
    Delete an item from inventory.
    
    Args:
        item_id: ID of item to delete
    
    Returns:
        True if successful, False otherwise
    """
    inventory = load_inventory()
    
    for i, item in enumerate(inventory):
        if item['id'] == item_id:
            inventory.pop(i)
            return save_inventory(inventory)
    
    return False


def get_low_stock_items() -> List[Dict]:
    """
    Get items with low stock levels.
    
    Returns:
        List of items below minimum stock level
    """
    inventory = load_inventory()
    return [item for item in inventory if item['quantity'] <= item['min_stock']]


def get_categories() -> List[str]:
    """
    Get all unique categories.
    
    Returns:
        List of category names
    """
    inventory = load_inventory()
    categories = set(item['category'] for item in inventory)
    return sorted(list(categories))


def calculate_inventory_value() -> float:
    """
    Calculate total value of all inventory.
    
    Returns:
        Total inventory value
    """
    inventory = load_inventory()
    return sum(item['quantity'] * item['price'] for item in inventory)


def get_inventory_summary() -> Dict:
    """
    Get summary statistics of inventory.
    
    Returns:
        Dictionary with summary statistics
    """
    inventory = load_inventory()
    
    if not inventory:
        return {
            'total_items': 0,
            'total_quantity': 0,
            'total_value': 0.0,
            'categories': 0,
            'low_stock_items': 0
        }
    
    return {
        'total_items': len(inventory),
        'total_quantity': sum(item['quantity'] for item in inventory),
        'total_value': calculate_inventory_value(),
        'categories': len(get_categories()),
        'low_stock_items': len(get_low_stock_items())
    }
