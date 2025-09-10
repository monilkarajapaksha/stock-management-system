"""
Data Manager Module

Handles data persistence using JSON files.
Implements functional programming principles for data operations.
"""

import json
import os
from typing import Dict, List, Any, Optional
from .utils import get_current_timestamp


def get_data_file_path(filename: str) -> str:
    """Get full path for data file."""
    current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(current_dir, 'data', filename)


def load_json_data(filename: str) -> List[Dict]:
    """
    Load data from JSON file.
    
    Args:
        filename: Name of the JSON file
    
    Returns:
        List of dictionaries containing the data
    """
    filepath = get_data_file_path(filename)
    try:
        with open(filepath, 'r', encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        print(f"Error: Could not decode {filename}. Starting with empty data.")
        return []


def save_json_data(filename: str, data: List[Dict]) -> bool:
    """
    Save data to JSON file.
    
    Args:
        filename: Name of the JSON file
        data: List of dictionaries to save
    
    Returns:
        True if successful, False otherwise
    """
    filepath = get_data_file_path(filename)
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving data to {filename}: {e}")
        return False


def load_inventory() -> List[Dict]:
    """Load inventory data from JSON file."""
    return load_json_data('inventory.json')


def save_inventory(inventory: List[Dict]) -> bool:
    """Save inventory data to JSON file."""
    return save_json_data('inventory.json', inventory)


def load_transactions() -> List[Dict]:
    """Load transaction data from JSON file."""
    return load_json_data('transactions.json')


def save_transactions(transactions: List[Dict]) -> bool:
    """Save transaction data to JSON file."""
    return save_json_data('transactions.json', transactions)


def backup_data() -> bool:
    """
    Create backup of all data files.
    
    Returns:
        True if backup successful, False otherwise
    """
    try:
        timestamp = get_current_timestamp().replace(':', '-').replace('.', '-')
        
        # Backup inventory
        inventory = load_inventory()
        if inventory:
            backup_filename = f'inventory_backup_{timestamp}.json'
            save_json_data(backup_filename, inventory)
        
        # Backup transactions
        transactions = load_transactions()
        if transactions:
            backup_filename = f'transactions_backup_{timestamp}.json'
            save_json_data(backup_filename, transactions)
        
        return True
    except Exception as e:
        print(f"Error creating backup: {e}")
        return False


def initialize_data_files():
    """Initialize data files if they don't exist."""
    # Initialize inventory file
    if not os.path.exists(get_data_file_path('inventory.json')):
        save_inventory([])
    
    # Initialize transactions file
    if not os.path.exists(get_data_file_path('transactions.json')):
        save_transactions([])


def export_data_to_csv(data: List[Dict], filename: str, headers: List[str]) -> bool:
    """
    Export data to CSV format.
    
    Args:
        data: List of dictionaries to export
        filename: Name of the CSV file
        headers: List of header names
    
    Returns:
        True if successful, False otherwise
    """
    try:
        filepath = get_data_file_path(filename)
        with open(filepath, 'w', encoding='utf-8') as file:
            # Write headers
            file.write(','.join(headers) + '\n')
            
            # Write data rows
            for item in data:
                row = []
                for header in headers:
                    value = str(item.get(header, ''))
                    # Escape commas in values
                    if ',' in value:
                        value = f'"{value}"'
                    row.append(value)
                file.write(','.join(row) + '\n')
        
        return True
    except Exception as e:
        print(f"Error exporting to CSV: {e}")
        return False
