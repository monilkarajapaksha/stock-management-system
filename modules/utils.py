"""
Utility Functions Module

Contains helper functions and common utilities used across the system.
Implements functional programming principles with pure functions.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid


def generate_item_id() -> str:
    """Generate a unique ID for an item."""
    return str(uuid.uuid4())[:8]


def generate_transaction_id() -> str:
    """Generate a unique ID for a transaction."""
    return str(uuid.uuid4())[:8]


def get_current_timestamp() -> str:
    """Get current timestamp in ISO format."""
    return datetime.now().isoformat()


def format_currency(amount: float) -> str:
    """Format amount as currency string."""
    return f"${amount:.2f}"


def validate_positive_number(value: Any) -> bool:
    """Check if value is a positive number."""
    try:
        num = float(value)
        return num > 0
    except (ValueError, TypeError):
        return False


def validate_non_negative_number(value: Any) -> bool:
    """Check if value is a non-negative number."""
    try:
        num = float(value)
        return num >= 0
    except (ValueError, TypeError):
        return False


def validate_positive_integer(value: Any) -> bool:
    """Check if value is a positive integer."""
    try:
        num = int(value)
        return num > 0
    except (ValueError, TypeError):
        return False


def safe_input(prompt: str, validator=None, error_message: str = "Invalid input. Please try again.") -> str:
    """
    Get user input with validation.
    
    Args:
        prompt: Input prompt message
        validator: Function to validate input
        error_message: Message to show on validation failure
    
    Returns:
        Valid user input
    """
    while True:
        user_input = input(prompt).strip()
        if validator is None or validator(user_input):
            return user_input
        print(error_message)


def filter_by_key(data: List[Dict], key: str, value: Any) -> List[Dict]:
    """Filter list of dictionaries by key-value pair."""
    return [item for item in data if item.get(key) == value]


def search_by_key(data: List[Dict], key: str, search_term: str) -> List[Dict]:
    """Search list of dictionaries by partial match in key value."""
    search_term = search_term.lower()
    return [item for item in data if search_term in str(item.get(key, '')).lower()]


def sort_by_key(data: List[Dict], key: str, reverse: bool = False) -> List[Dict]:
    """Sort list of dictionaries by key."""
    return sorted(data, key=lambda x: x.get(key, ''), reverse=reverse)


def calculate_total_value(items: List[Dict], quantity_key: str = 'quantity', price_key: str = 'price') -> float:
    """Calculate total value of items."""
    return sum(item.get(quantity_key, 0) * item.get(price_key, 0) for item in items)


def format_table_row(values: List[str], widths: List[int]) -> str:
    """Format a table row with specified column widths."""
    formatted_values = []
    for value, width in zip(values, widths):
        formatted_values.append(str(value)[:width].ljust(width))
    return " | ".join(formatted_values)


def print_table(headers: List[str], rows: List[List[str]], widths: List[int] = None):
    """Print a formatted table."""
    if not widths:
        widths = [max(len(str(header)), max(len(str(row[i])) for row in rows) if rows else 0) 
                 for i, header in enumerate(headers)]
    
    # Print header
    print(format_table_row(headers, widths))
    print("-" * (sum(widths) + 3 * (len(widths) - 1)))
    
    # Print rows
    for row in rows:
        print(format_table_row(row, widths))


def confirm_action(message: str) -> bool:
    """Get user confirmation for an action."""
    response = input(f"{message} (y/n): ").strip().lower()
    return response in ['y', 'yes']
