"""
Transactions Page - Process Purchases and Sales
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import sys
import os

# Add the modules directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.inventory import find_item_by_id, get_all_items
from modules.transactions import (
    process_purchase, process_sale, validate_transaction_data,
    get_all_transactions, get_transactions_by_item, calculate_transaction_totals
)
from modules.utils import format_currency

st.set_page_config(page_title="Transactions", page_icon="💰", layout="wide")

def main():
    st.title("💰 Transaction Management")
    st.markdown("Process purchases (stock in) and sales (stock out) transactions")
    
    # Create tabs for different transaction types
    tab1, tab2, tab3 = st.tabs(["📦 Purchase (Stock In)", "📤 Sale (Stock Out)", "📋 Transaction History"])
    
    with tab1:
        purchase_section()
    
    with tab2:
        sale_section()
    
    with tab3:
        transaction_history_section()

def purchase_section():
    """Handle purchase transactions (stock in)."""
    st.subheader("📦 Purchase Items (Stock In)")
    st.info("Use this section to record incoming inventory from suppliers or purchases")
    
    items = get_all_items()
    
    if items:
        with st.form("purchase_form"):
            # Item selection
            item_options = {f"{item['name']} - {item['category']} (Current Stock: {item['quantity']})": item['id'] for item in items}
            
            selected_item = st.selectbox(
                "Select Item to Purchase",
                [""] + list(item_options.keys()),
                help="Choose the item you want to add stock for"
            )
            
            if selected_item:
                item_id = item_options[selected_item]
                item = find_item_by_id(item_id)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    quantity = st.number_input(
                        "Quantity to Purchase",
                        min_value=1,
                        value=1,
                        help="Number of units to add to inventory"
                    )
                    
                    unit_price = st.number_input(
                        "Unit Purchase Price ($)",
                        min_value=0.01,
                        format="%.2f",
                        help="Cost per unit from supplier"
                    )
                
                with col2:
                    notes = st.text_area(
                        "Purchase Notes (Optional)",
                        placeholder="Supplier info, invoice number, delivery date, etc.",
                        help="Additional information about this purchase"
                    )
                    
                    if quantity and unit_price:
                        total_cost = quantity * unit_price
                        st.metric("💰 Total Purchase Cost", format_currency(total_cost))
                        st.metric("📈 New Stock Level", item['quantity'] + quantity)
            
            submit = st.form_submit_button("🛒 Process Purchase", type="primary")
            
            if submit and selected_item:
                if quantity and unit_price:
                    is_valid, error_msg = validate_transaction_data(str(quantity), str(unit_price))
                    if is_valid:
                        success, message = process_purchase(item_id, quantity, unit_price, notes)
                        if success:
                            st.success(f"✅ {message}")
                            st.balloons()
                        else:
                            st.error(f"❌ {message}")
                    else:
                        st.error(f"❌ Validation Error: {error_msg}")
                else:
                    st.error("❌ Please enter valid quantity and price")
            elif submit:
                st.error("❌ Please select an item first")
    else:
        st.warning("📭 No items available for purchase. Please add items to inventory first.")
        if st.button("➕ Add New Item"):
            st.switch_page("pages/02_📝_Manage_Inventory.py")

def sale_section():
    """Handle sale transactions (stock out)."""
    st.subheader("📤 Sell Items (Stock Out)")
    st.info("Use this section to record sales or issue items from inventory")
    
    # Get items with available stock
    all_items = get_all_items()
    available_items = [item for item in all_items if item['quantity'] > 0]
    
    if available_items:
        with st.form("sale_form"):
            # Item selection
            item_options = {f"{item['name']} - {item['category']} (Available: {item['quantity']})": item['id'] for item in available_items}
            
            selected_item = st.selectbox(
                "Select Item to Sell",
                [""] + list(item_options.keys()),
                help="Choose the item you want to sell or issue"
            )
            
            if selected_item:
                item_id = item_options[selected_item]
                item = find_item_by_id(item_id)
                max_quantity = item['quantity']
                
                col1, col2 = st.columns(2)
                
                with col1:
                    quantity = st.number_input(
                        f"Quantity to Sell (Max: {max_quantity})",
                        min_value=1,
                        max_value=max_quantity,
                        value=1,
                        help=f"Maximum available: {max_quantity} units"
                    )
                    
                    unit_price = st.number_input(
                        "Unit Sale Price ($)",
                        min_value=0.01,
                        value=float(item['price']),
                        format="%.2f",
                        help="Selling price per unit"
                    )
                
                with col2:
                    notes = st.text_area(
                        "Sale Notes (Optional)",
                        placeholder="Customer info, order number, delivery details, etc.",
                        help="Additional information about this sale"
                    )
                    
                    if quantity and unit_price:
                        total_revenue = quantity * unit_price
                        st.metric("💰 Total Sale Revenue", format_currency(total_revenue))
                        st.metric("📉 Remaining Stock", max_quantity - quantity)
                        
                        # Profit calculation
                        profit_per_unit = unit_price - item['price']
                        total_profit = profit_per_unit * quantity
                        profit_color = "normal" if total_profit >= 0 else "inverse"
                        st.metric("📊 Estimated Profit", format_currency(total_profit), delta_color=profit_color)
            
            submit = st.form_submit_button("💸 Process Sale", type="primary")
            
            if submit and selected_item:
                if quantity and unit_price:
                    is_valid, error_msg = validate_transaction_data(str(quantity), str(unit_price))
                    if is_valid:
                        success, message = process_sale(item_id, quantity, unit_price, notes)
                        if success:
                            st.success(f"✅ {message}")
                            st.balloons()
                        else:
                            st.error(f"❌ {message}")
                    else:
                        st.error(f"❌ Validation Error: {error_msg}")
                else:
                    st.error("❌ Please enter valid quantity and price")
            elif submit:
                st.error("❌ Please select an item first")
    else:
        st.warning("📭 No items with available stock for sale.")
        st.info("💡 Process some purchases first to add stock, or check if all items are out of stock.")

def transaction_history_section():
    """Display transaction history and analytics."""
    st.subheader("📋 Transaction History")
    
    transactions = get_all_transactions()
    
    if transactions:
        # Summary metrics
        totals = calculate_transaction_totals()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Transactions",
                totals['total_sales_count'] + totals['total_purchases_count']
            )
        
        with col2:
            st.metric(
                "Total Sales Revenue",
                format_currency(totals['total_sales_amount']),
                f"{totals['total_sales_count']} sales"
            )
        
        with col3:
            st.metric(
                "Total Purchase Cost",
                format_currency(totals['total_purchases_amount']),
                f"{totals['total_purchases_count']} purchases"
            )
        
        with col4:
            net_amount = totals['net_amount']
            delta_color = "normal" if net_amount >= 0 else "inverse"
            st.metric(
                "Net Amount",
                format_currency(net_amount),
                delta_color=delta_color
            )
        
        # Filters
        st.markdown("### 🔍 Filter Transactions")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            transaction_type = st.selectbox("Transaction Type", ["All", "purchase", "sale"])
        
        with col2:
            items = get_all_items()
            item_options = {item['name']: item['id'] for item in items}
            selected_item_filter = st.selectbox("Filter by Item", ["All"] + list(item_options.keys()))
        
        with col3:
            limit = st.number_input("Show Last N Transactions", min_value=10, max_value=1000, value=50)
        
        with col4:
            sort_order = st.selectbox("Sort Order", ["Newest First", "Oldest First"])
        
        # Apply filters
        filtered_transactions = transactions.copy()
        
        if transaction_type != "All":
            filtered_transactions = [t for t in filtered_transactions if t['type'] == transaction_type]
        
        if selected_item_filter != "All":
            item_id = item_options[selected_item_filter]
            filtered_transactions = get_transactions_by_item(item_id)
        
        # Sort and limit
        if sort_order == "Oldest First":
            filtered_transactions = sorted(filtered_transactions, key=lambda x: x['timestamp'])
        else:
            filtered_transactions = sorted(filtered_transactions, key=lambda x: x['timestamp'], reverse=True)
        
        display_transactions = filtered_transactions[-limit:] if sort_order == "Oldest First" else filtered_transactions[:limit]
        
        if display_transactions:
            # Create DataFrame for display
            df = pd.DataFrame(display_transactions)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['date'] = df['timestamp'].dt.strftime('%Y-%m-%d')
            df['time'] = df['timestamp'].dt.strftime('%H:%M:%S')
            
            # Get item names
            item_name_map = {item['id']: item['name'] for item in items}
            df['item_name'] = df['item_id'].map(item_name_map)
            
            # Format amounts
            df['formatted_amount'] = df['total_amount'].apply(lambda x: format_currency(x))
            df['formatted_unit_price'] = df['unit_price'].apply(lambda x: format_currency(x))
            
            # Display table
            display_df = df[['date', 'time', 'type', 'item_name', 'quantity', 'formatted_unit_price', 'formatted_amount', 'notes']].copy()
            
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "date": "Date",
                    "time": "Time",
                    "type": "Type",
                    "item_name": "Item",
                    "quantity": "Qty",
                    "formatted_unit_price": "Unit Price",
                    "formatted_amount": "Total Amount",
                    "notes": "Notes"
                }
            )
            
            # Transaction analytics
            if len(display_transactions) > 1:
                st.markdown("### 📊 Transaction Analytics")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Daily transaction volume
                    daily_data = df.groupby(['date', 'type']).size().reset_index(name='count')
                    if not daily_data.empty:
                        fig = px.bar(
                            daily_data,
                            x='date',
                            y='count',
                            color='type',
                            title="Daily Transaction Volume",
                            color_discrete_map={'purchase': '#1f77b4', 'sale': '#ff7f0e'}
                        )
                        fig.update_xaxes(tickangle=45)
                        st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    # Transaction amounts over time
                    fig = px.line(
                        df,
                        x='date',
                        y='total_amount',
                        color='type',
                        title="Transaction Amounts Over Time",
                        markers=True
                    )
                    fig.update_xaxes(tickangle=45)
                    st.plotly_chart(fig, use_container_width=True)
            
            # Export option
            if st.button("📥 Export Filtered Transactions"):
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"transactions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        else:
            st.info("No transactions match the selected filters.")
    else:
        st.info("📭 No transactions recorded yet. Start by processing some purchases or sales!")

if __name__ == "__main__":
    main()
