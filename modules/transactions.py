"""
Transactions Module

Handles purchase (stock in) and sale (stock out) transactions.
Implements functional programming principles for transaction management.
"""

from typing import Dict, List, Optional, Tuple
from .utils import generate_transaction_id, get_current_timestamp, validate_positive_number
from .data_manager import load_transactions, save_transactions
from .inventory import find_item_by_id, update_item_quantity, get_all_items


def create_transaction(item_id: str, transaction_type: str, quantity: int, 
                      unit_price: float, notes: str = "") -> Dict:
    """
    Create a transaction record.
    
    Args:
        item_id: ID of the item
        transaction_type: 'purchase' or 'sale'
        quantity: Number of items
        unit_price: Price per unit
        notes: Additional notes
    
    Returns:
        Dictionary representing the transaction
    """
    total_amount = quantity * unit_price
    
    return {
        'id': generate_transaction_id(),
        'item_id': item_id,
        'type': transaction_type,
        'quantity': int(quantity),
        'unit_price': float(unit_price),
        'total_amount': total_amount,
        'notes': notes.strip(),
        'timestamp': get_current_timestamp()
    }


def validate_transaction_data(quantity: str, unit_price: str) -> Tuple[bool, str]:
    """
    Validate transaction data.
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not validate_positive_number(quantity):
        return False, "Quantity must be a positive number"
    
    if not validate_positive_number(unit_price):
        return False, "Unit price must be a positive number"
    
    return True, ""


def process_purchase(item_id: str, quantity: int, unit_price: float, notes: str = "") -> Tuple[bool, str]:
    """
    Process a purchase transaction (stock in).
    
    Args:
        item_id: ID of the item to purchase
        quantity: Number of items to purchase
        unit_price: Price per unit
        notes: Additional notes
    
    Returns:
        Tuple of (success, message)
    """
    # Find the item
    item = find_item_by_id(item_id)
    if not item:
        return False, "Item not found"
    
    # Create transaction record
    transaction = create_transaction(item_id, 'purchase', quantity, unit_price, notes)
    
    # Update item quantity
    new_quantity = item['quantity'] + quantity
    if not update_item_quantity(item_id, new_quantity):
        return False, "Failed to update item quantity"
    
    # Save transaction
    transactions = load_transactions()
    transactions.append(transaction)
    if not save_transactions(transactions):
        # Rollback quantity update
        update_item_quantity(item_id, item['quantity'])
        return False, "Failed to save transaction"
    
    return True, f"Successfully purchased {quantity} units of {item['name']}"


def process_sale(item_id: str, quantity: int, unit_price: float, notes: str = "") -> Tuple[bool, str]:
    """
    Process a sale transaction (stock out).
    
    Args:
        item_id: ID of the item to sell
        quantity: Number of items to sell
        unit_price: Price per unit
        notes: Additional notes
    
    Returns:
        Tuple of (success, message)
    """
    # Find the item
    item = find_item_by_id(item_id)
    if not item:
        return False, "Item not found"
    
    # Check if sufficient stock is available
    if item['quantity'] < quantity:
        return False, f"Insufficient stock. Available: {item['quantity']}, Requested: {quantity}"
    
    # Create transaction record
    transaction = create_transaction(item_id, 'sale', quantity, unit_price, notes)
    
    # Update item quantity
    new_quantity = item['quantity'] - quantity
    if not update_item_quantity(item_id, new_quantity):
        return False, "Failed to update item quantity"
    
    # Save transaction
    transactions = load_transactions()
    transactions.append(transaction)
    if not save_transactions(transactions):
        # Rollback quantity update
        update_item_quantity(item_id, item['quantity'])
        return False, "Failed to save transaction"
    
    return True, f"Successfully sold {quantity} units of {item['name']}"


def get_all_transactions(sort_by: str = 'timestamp') -> List[Dict]:
    """
    Get all transactions.
    
    Args:
        sort_by: Field to sort by
    
    Returns:
        List of all transactions
    """
    transactions = load_transactions()
    return sorted(transactions, key=lambda x: x.get(sort_by, ''), reverse=True)


def get_transactions_by_item(item_id: str) -> List[Dict]:
    """
    Get all transactions for a specific item.
    
    Args:
        item_id: ID of the item
    
    Returns:
        List of transactions for the item
    """
    transactions = load_transactions()
    item_transactions = [t for t in transactions if t['item_id'] == item_id]
    return sorted(item_transactions, key=lambda x: x['timestamp'], reverse=True)


def get_transactions_by_type(transaction_type: str) -> List[Dict]:
    """
    Get transactions by type.
    
    Args:
        transaction_type: 'purchase' or 'sale'
    
    Returns:
        List of transactions of the specified type
    """
    transactions = load_transactions()
    filtered_transactions = [t for t in transactions if t['type'] == transaction_type]
    return sorted(filtered_transactions, key=lambda x: x['timestamp'], reverse=True)


def get_transactions_by_date_range(start_date: str, end_date: str) -> List[Dict]:
    """
    Get transactions within a date range.
    
    Args:
        start_date: Start date (ISO format)
        end_date: End date (ISO format)
    
    Returns:
        List of transactions in the date range
    """
    transactions = load_transactions()
    filtered_transactions = [
        t for t in transactions 
        if start_date <= t['timestamp'] <= end_date
    ]
    return sorted(filtered_transactions, key=lambda x: x['timestamp'], reverse=True)


def calculate_transaction_totals() -> Dict:
    """
    Calculate total sales and purchases.
    
    Returns:
        Dictionary with transaction totals
    """
    transactions = load_transactions()
    
    total_sales = sum(t['total_amount'] for t in transactions if t['type'] == 'sale')
    total_purchases = sum(t['total_amount'] for t in transactions if t['type'] == 'purchase')
    
    sales_count = len([t for t in transactions if t['type'] == 'sale'])
    purchases_count = len([t for t in transactions if t['type'] == 'purchase'])
    
    return {
        'total_sales_amount': total_sales,
        'total_purchases_amount': total_purchases,
        'total_sales_count': sales_count,
        'total_purchases_count': purchases_count,
        'net_amount': total_sales - total_purchases
    }


def get_transaction_summary_by_item() -> List[Dict]:
    """
    Get transaction summary grouped by item.
    
    Returns:
        List of dictionaries with item transaction summaries
    """
    transactions = load_transactions()
    items = get_all_items()
    
    summary = []
    
    for item in items:
        item_transactions = get_transactions_by_item(item['id'])
        
        sales = [t for t in item_transactions if t['type'] == 'sale']
        purchases = [t for t in item_transactions if t['type'] == 'purchase']
        
        total_sold = sum(t['quantity'] for t in sales)
        total_purchased = sum(t['quantity'] for t in purchases)
        total_sales_amount = sum(t['total_amount'] for t in sales)
        total_purchases_amount = sum(t['total_amount'] for t in purchases)
        
        summary.append({
            'item_id': item['id'],
            'item_name': item['name'],
            'total_sold': total_sold,
            'total_purchased': total_purchased,
            'total_sales_amount': total_sales_amount,
            'total_purchases_amount': total_purchases_amount,
            'current_stock': item['quantity']
        })
    
    return summary


def delete_transaction(transaction_id: str) -> bool:
    """
    Delete a transaction (for admin purposes).
    
    Args:
        transaction_id: ID of transaction to delete
    
    Returns:
        True if successful, False otherwise
    """
    transactions = load_transactions()
    
    for i, transaction in enumerate(transactions):
        if transaction['id'] == transaction_id:
            transactions.pop(i)
            return save_transactions(transactions)
    
    return False
