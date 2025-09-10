"""
Reports Module

Generates various reports for the inventory system.
Implements functional programming principles for report generation.
"""

from typing import Dict, List, Optional
from .utils import format_currency, print_table, get_current_timestamp
from .inventory import (
    get_all_items, get_low_stock_items, calculate_inventory_value,
    get_inventory_summary, get_categories
)
from .transactions import (
    get_all_transactions, get_transactions_by_item, calculate_transaction_totals,
    get_transaction_summary_by_item
)
from .data_manager import export_data_to_csv


def generate_inventory_report() -> str:
    """
    Generate a comprehensive inventory report.
    
    Returns:
        Formatted inventory report as string
    """
    items = get_all_items()
    summary = get_inventory_summary()
    
    report = []
    report.append("=" * 80)
    report.append("INVENTORY REPORT")
    report.append("=" * 80)
    report.append(f"Generated on: {get_current_timestamp()}")
    report.append("")
    
    # Summary section
    report.append("INVENTORY SUMMARY")
    report.append("-" * 40)
    report.append(f"Total Items: {summary['total_items']}")
    report.append(f"Total Quantity: {summary['total_quantity']}")
    report.append(f"Total Value: {format_currency(summary['total_value'])}")
    report.append(f"Categories: {summary['categories']}")
    report.append(f"Low Stock Items: {summary['low_stock_items']}")
    report.append("")
    
    # Items listing
    if items:
        report.append("CURRENT INVENTORY")
        report.append("-" * 40)
        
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
        
        # Convert to string format for report
        widths = [8, 20, 15, 8, 10, 12, 9]
        report.append(" | ".join(h.ljust(w) for h, w in zip(headers, widths)))
        report.append("-" * (sum(widths) + 3 * (len(widths) - 1)))
        
        for row in rows:
            report.append(" | ".join(val.ljust(w) for val, w in zip(row, widths)))
    else:
        report.append("No items in inventory.")
    
    report.append("")
    report.append("=" * 80)
    
    return "\n".join(report)


def generate_low_stock_report() -> str:
    """
    Generate a low stock items report.
    
    Returns:
        Formatted low stock report as string
    """
    low_stock_items = get_low_stock_items()
    
    report = []
    report.append("=" * 60)
    report.append("LOW STOCK ALERT REPORT")
    report.append("=" * 60)
    report.append(f"Generated on: {get_current_timestamp()}")
    report.append("")
    
    if low_stock_items:
        report.append(f"Found {len(low_stock_items)} items with low stock:")
        report.append("")
        
        headers = ["ID", "Name", "Category", "Current", "Min Stock", "Need"]
        rows = []
        
        for item in low_stock_items:
            needed = max(0, item['min_stock'] - item['quantity'])
            rows.append([
                item['id'],
                item['name'][:20],
                item['category'][:15],
                str(item['quantity']),
                str(item['min_stock']),
                str(needed)
            ])
        
        # Convert to string format for report
        widths = [8, 20, 15, 7, 9, 6]
        report.append(" | ".join(h.ljust(w) for h, w in zip(headers, widths)))
        report.append("-" * (sum(widths) + 3 * (len(widths) - 1)))
        
        for row in rows:
            report.append(" | ".join(val.ljust(w) for val, w in zip(row, widths)))
    else:
        report.append("All items are above minimum stock levels.")
    
    report.append("")
    report.append("=" * 60)
    
    return "\n".join(report)


def generate_transaction_history_report(item_id: Optional[str] = None) -> str:
    """
    Generate transaction history report.
    
    Args:
        item_id: If provided, show transactions for specific item only
    
    Returns:
        Formatted transaction history report as string
    """
    if item_id:
        transactions = get_transactions_by_item(item_id)
        title = f"TRANSACTION HISTORY FOR ITEM {item_id}"
    else:
        transactions = get_all_transactions()
        title = "COMPLETE TRANSACTION HISTORY"
    
    report = []
    report.append("=" * 80)
    report.append(title)
    report.append("=" * 80)
    report.append(f"Generated on: {get_current_timestamp()}")
    report.append("")
    
    if transactions:
        report.append(f"Total transactions: {len(transactions)}")
        report.append("")
        
        headers = ["ID", "Item ID", "Type", "Quantity", "Unit Price", "Total", "Date"]
        rows = []
        
        for transaction in transactions:
            rows.append([
                transaction['id'],
                transaction['item_id'],
                transaction['type'].capitalize(),
                str(transaction['quantity']),
                format_currency(transaction['unit_price']),
                format_currency(transaction['total_amount']),
                transaction['timestamp'][:10]  # Date only
            ])
        
        # Convert to string format for report
        widths = [8, 8, 8, 8, 10, 12, 10]
        report.append(" | ".join(h.ljust(w) for h, w in zip(headers, widths)))
        report.append("-" * (sum(widths) + 3 * (len(widths) - 1)))
        
        for row in rows:
            report.append(" | ".join(val.ljust(w) for val, w in zip(row, widths)))
        
        # Add transaction totals
        if not item_id:  # Only show totals for complete history
            totals = calculate_transaction_totals()
            report.append("")
            report.append("TRANSACTION TOTALS")
            report.append("-" * 20)
            report.append(f"Total Sales: {format_currency(totals['total_sales_amount'])} ({totals['total_sales_count']} transactions)")
            report.append(f"Total Purchases: {format_currency(totals['total_purchases_amount'])} ({totals['total_purchases_count']} transactions)")
            report.append(f"Net Amount: {format_currency(totals['net_amount'])}")
    else:
        report.append("No transactions found.")
    
    report.append("")
    report.append("=" * 80)
    
    return "\n".join(report)


def generate_category_report() -> str:
    """
    Generate a report grouped by categories.
    
    Returns:
        Formatted category report as string
    """
    categories = get_categories()
    all_items = get_all_items()
    
    report = []
    report.append("=" * 70)
    report.append("INVENTORY BY CATEGORY REPORT")
    report.append("=" * 70)
    report.append(f"Generated on: {get_current_timestamp()}")
    report.append("")
    
    if categories:
        for category in categories:
            category_items = [item for item in all_items if item['category'] == category]
            category_value = sum(item['quantity'] * item['price'] for item in category_items)
            category_quantity = sum(item['quantity'] for item in category_items)
            
            report.append(f"CATEGORY: {category.upper()}")
            report.append("-" * 30)
            report.append(f"Items: {len(category_items)}")
            report.append(f"Total Quantity: {category_quantity}")
            report.append(f"Total Value: {format_currency(category_value)}")
            report.append("")
            
            if category_items:
                headers = ["Name", "Quantity", "Price", "Value"]
                rows = []
                
                for item in category_items:
                    value = item['quantity'] * item['price']
                    rows.append([
                        item['name'][:25],
                        str(item['quantity']),
                        format_currency(item['price']),
                        format_currency(value)
                    ])
                
                # Convert to string format for report
                widths = [25, 8, 10, 12]
                report.append(" | ".join(h.ljust(w) for h, w in zip(headers, widths)))
                report.append("-" * (sum(widths) + 3 * (len(widths) - 1)))
                
                for row in rows:
                    report.append(" | ".join(val.ljust(w) for val, w in zip(row, widths)))
            
            report.append("")
    else:
        report.append("No categories found.")
    
    report.append("=" * 70)
    
    return "\n".join(report)


def generate_financial_summary_report() -> str:
    """
    Generate a financial summary report.
    
    Returns:
        Formatted financial summary report as string
    """
    inventory_value = calculate_inventory_value()
    transaction_totals = calculate_transaction_totals()
    item_summaries = get_transaction_summary_by_item()
    
    report = []
    report.append("=" * 60)
    report.append("FINANCIAL SUMMARY REPORT")
    report.append("=" * 60)
    report.append(f"Generated on: {get_current_timestamp()}")
    report.append("")
    
    # Overall financial summary
    report.append("OVERALL FINANCIAL SUMMARY")
    report.append("-" * 30)
    report.append(f"Current Inventory Value: {format_currency(inventory_value)}")
    report.append(f"Total Sales Revenue: {format_currency(transaction_totals['total_sales_amount'])}")
    report.append(f"Total Purchase Cost: {format_currency(transaction_totals['total_purchases_amount'])}")
    report.append(f"Net Revenue: {format_currency(transaction_totals['net_amount'])}")
    report.append("")
    
    # Sales summary
    report.append("SALES ACTIVITY")
    report.append("-" * 15)
    report.append(f"Total Sales Transactions: {transaction_totals['total_sales_count']}")
    report.append(f"Total Purchase Transactions: {transaction_totals['total_purchases_count']}")
    
    if transaction_totals['total_sales_count'] > 0:
        avg_sale = transaction_totals['total_sales_amount'] / transaction_totals['total_sales_count']
        report.append(f"Average Sale Amount: {format_currency(avg_sale)}")
    
    if transaction_totals['total_purchases_count'] > 0:
        avg_purchase = transaction_totals['total_purchases_amount'] / transaction_totals['total_purchases_count']
        report.append(f"Average Purchase Amount: {format_currency(avg_purchase)}")
    
    report.append("")
    
    # Top performing items (by sales revenue)
    if item_summaries:
        top_items = sorted(item_summaries, key=lambda x: x['total_sales_amount'], reverse=True)[:5]
        
        report.append("TOP 5 ITEMS BY SALES REVENUE")
        report.append("-" * 35)
        
        for i, item in enumerate(top_items, 1):
            report.append(f"{i}. {item['item_name']}: {format_currency(item['total_sales_amount'])}")
    
    report.append("")
    report.append("=" * 60)
    
    return "\n".join(report)


def print_inventory_report():
    """Print the inventory report to console."""
    print(generate_inventory_report())


def print_low_stock_report():
    """Print the low stock report to console."""
    print(generate_low_stock_report())


def print_transaction_history_report(item_id: Optional[str] = None):
    """Print the transaction history report to console."""
    print(generate_transaction_history_report(item_id))


def print_category_report():
    """Print the category report to console."""
    print(generate_category_report())


def print_financial_summary_report():
    """Print the financial summary report to console."""
    print(generate_financial_summary_report())


def export_inventory_to_csv() -> bool:
    """
    Export inventory data to CSV file.
    
    Returns:
        True if successful, False otherwise
    """
    items = get_all_items()
    headers = ['id', 'name', 'category', 'price', 'quantity', 'min_stock', 'created_at', 'updated_at']
    return export_data_to_csv(items, 'inventory_export.csv', headers)


def export_transactions_to_csv() -> bool:
    """
    Export transaction data to CSV file.
    
    Returns:
        True if successful, False otherwise
    """
    transactions = get_all_transactions()
    headers = ['id', 'item_id', 'type', 'quantity', 'unit_price', 'total_amount', 'notes', 'timestamp']
    return export_data_to_csv(transactions, 'transactions_export.csv', headers)
