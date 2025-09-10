"""
Report Generation Demo

Generates sample reports to demonstrate the reporting capabilities.
"""

import sys
import os

# Add the modules directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.reports import (
    generate_inventory_report, generate_financial_summary_report,
    export_inventory_to_csv, export_transactions_to_csv
)


def generate_sample_reports():
    """Generate sample reports for demonstration."""
    
    print("GENERATING SAMPLE REPORTS...")
    print("="*60)
    
    # Generate inventory report
    print("\n1. INVENTORY REPORT")
    print("-"*30)
    inventory_report = generate_inventory_report()
    print(inventory_report)
    
    # Generate financial summary
    print("\n2. FINANCIAL SUMMARY REPORT")
    print("-"*35)
    financial_report = generate_financial_summary_report()
    print(financial_report)
    
    # Export data
    print("\n3. DATA EXPORT")
    print("-"*15)
    
    if export_inventory_to_csv():
        print("✅ Inventory exported to CSV")
    else:
        print("❌ Failed to export inventory")
    
    if export_transactions_to_csv():
        print("✅ Transactions exported to CSV")
    else:
        print("❌ Failed to export transactions")


if __name__ == "__main__":
    generate_sample_reports()
