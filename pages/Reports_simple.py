"""
Reports Page - Basic Stock and Transaction Reports
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import sys
import os

# Add the modules directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.inventory import get_all_items, get_low_stock_items
from modules.transactions import get_all_transactions, get_transactions_by_item
from modules.utils import format_currency

st.set_page_config(page_title="Reports", page_icon="📋", layout="wide")

def main():
    st.title("Reports")
    st.markdown("Basic stock and transaction reports")
    
    # Create tabs for different report types
    tab1, tab2, tab3 = st.tabs(["Current Stock", "Low Stock Items", "Transaction History"])
    
    with tab1:
        current_stock_report()
    
    with tab2:
        low_stock_report()
    
    with tab3:
        transaction_history_report()

def current_stock_report():
    """Display current stock listing with totals."""
    st.subheader("Current Stock Report")
    
    items = get_all_items()
    
    if items:
        # Calculate totals
        total_items = len(items)
        total_quantity = sum(item['quantity'] for item in items)
        total_value = sum(item['quantity'] * item['price'] for item in items)
        
        # Display summary metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Items", total_items)
        
        with col2:
            st.metric("Total Quantity", total_quantity)
        
        with col3:
            st.metric("Total Value", format_currency(total_value))
        
        # Display items table
        df = pd.DataFrame(items)
        df['total_value'] = df['quantity'] * df['price']
        df['formatted_price'] = df['price'].apply(format_currency)
        df['formatted_total'] = df['total_value'].apply(format_currency)
        
        display_df = df[['name', 'category', 'quantity', 'formatted_price', 'formatted_total']].copy()
        
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "name": "Item Name",
                "category": "Category",
                "quantity": "Stock Quantity",
                "formatted_price": "Unit Price",
                "formatted_total": "Total Value"
            }
        )
    else:
        st.info("No items in inventory")

def low_stock_report():
    """Display items below minimum stock level."""
    st.subheader("Low Stock Items")
    
    low_stock_items = get_low_stock_items()
    
    if low_stock_items:
        st.warning(f"{len(low_stock_items)} items are below minimum stock level")
        
        df = pd.DataFrame(low_stock_items)
        df['shortage'] = df['min_stock'] - df['quantity']
        
        display_df = df[['name', 'category', 'quantity', 'min_stock', 'shortage']].copy()
        
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "name": "Item Name",
                "category": "Category",
                "quantity": "Current Stock",
                "min_stock": "Minimum Required",
                "shortage": "Units Needed"
            }
        )
    else:
        st.success("All items are above minimum stock levels")

def transaction_history_report():
    """Display transaction history for a selected item."""
    st.subheader("Transaction History")
    
    items = get_all_items()
    
    if items:
        # Item selection
        item_options = {f"{item['name']} - {item['category']}": item['id'] for item in items}
        selected_item = st.selectbox("Select Item", list(item_options.keys()))
        
        if selected_item:
            item_id = item_options[selected_item]
            transactions = get_transactions_by_item(item_id)
            
            if transactions:
                st.info(f"Found {len(transactions)} transactions for {selected_item}")
                
                # Create DataFrame for display
                df = pd.DataFrame(transactions)
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                df['date'] = df['timestamp'].dt.strftime('%Y-%m-%d')
                df['time'] = df['timestamp'].dt.strftime('%H:%M:%S')
                df['formatted_unit_price'] = df['unit_price'].apply(format_currency)
                df['formatted_total'] = df['total_amount'].apply(format_currency)
                
                # Sort by date (newest first)
                df = df.sort_values('timestamp', ascending=False)
                
                display_df = df[['date', 'time', 'type', 'quantity', 'formatted_unit_price', 'formatted_total', 'notes']].copy()
                
                st.dataframe(
                    display_df,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "date": "Date",
                        "time": "Time",
                        "type": "Type",
                        "quantity": "Quantity",
                        "formatted_unit_price": "Unit Price",
                        "formatted_total": "Total Amount",
                        "notes": "Notes"
                    }
                )
                
                # Transaction summary for this item
                purchases = [t for t in transactions if t['type'] == 'purchase']
                sales = [t for t in transactions if t['type'] == 'sale']
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    total_purchased = sum(t['quantity'] for t in purchases)
                    st.metric("Total Purchased", total_purchased)
                
                with col2:
                    total_sold = sum(t['quantity'] for t in sales)
                    st.metric("Total Sold", total_sold)
                
                with col3:
                    net_quantity = total_purchased - total_sold
                    st.metric("Net Quantity", net_quantity)
                
            else:
                st.info(f"No transactions found for {selected_item}")
    else:
        st.info("No items available for transaction history")

if __name__ == "__main__":
    main()
