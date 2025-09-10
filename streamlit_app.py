"""
Stock Control System - Streamlit Web Frontend

A modern web-based interface for the inventory management system.
Built with Streamlit for interactive data visualization and management.

Author: Student Name
Course: Mechatronics - Functional Programming Assignment
Date: September 2025
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys
import os

# Add the modules directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.data_manager import initialize_data_files
from modules.inventory import (
    create_item, add_item_to_inventory, find_item_by_id, find_item_by_name,
    search_items, get_all_items, update_item, delete_item, validate_item_data,
    get_low_stock_items, get_categories, calculate_inventory_value,
    get_inventory_summary
)
from modules.transactions import (
    process_purchase, process_sale, validate_transaction_data,
    get_all_transactions, get_transactions_by_item, calculate_transaction_totals
)
from modules.utils import format_currency, validate_positive_number


# Page configuration
st.set_page_config(
    page_title="Stock Control System",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize data files
initialize_data_files()


def load_custom_css():
    """Load custom CSS for better styling."""
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .success-message {
        color: #28a745;
        font-weight: bold;
    }
    .error-message {
        color: #dc3545;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)


def display_dashboard():
    """Display the main dashboard with key metrics."""
    st.markdown('<h1 class="main-header">📦 Stock Control System Dashboard</h1>', unsafe_allow_html=True)
    
    # Get summary data
    summary = get_inventory_summary()
    low_stock = get_low_stock_items()
    transaction_totals = calculate_transaction_totals()
    
    # Key metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Items",
            value=summary['total_items'],
            delta=None
        )
    
    with col2:
        st.metric(
            label="Total Inventory Value",
            value=format_currency(summary['total_value']),
            delta=None
        )
    
    with col3:
        st.metric(
            label="Low Stock Alerts",
            value=len(low_stock),
            delta=None,
            delta_color="inverse"
        )
    
    with col4:
        st.metric(
            label="Total Revenue",
            value=format_currency(transaction_totals['total_sales_amount']),
            delta=None
        )
    
    # Charts row
    col1, col2 = st.columns(2)
    
    with col1:
        # Inventory by category chart
        items = get_all_items()
        if items:
            df_items = pd.DataFrame(items)
            category_summary = df_items.groupby('category').agg({
                'quantity': 'sum',
                'price': lambda x: (x * df_items.loc[x.index, 'quantity']).sum()
            }).reset_index()
            category_summary.columns = ['Category', 'Total Quantity', 'Total Value']
            
            fig_pie = px.pie(
                category_summary,
                values='Total Value',
                names='Category',
                title="Inventory Value by Category"
            )
            st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # Stock levels chart
        if items:
            df_stock = pd.DataFrame(items)[['name', 'quantity', 'min_stock']]
            df_stock = df_stock.head(10)  # Top 10 items
            
            fig_bar = go.Figure()
            fig_bar.add_trace(go.Bar(
                name='Current Stock',
                x=df_stock['name'],
                y=df_stock['quantity'],
                marker_color='lightblue'
            ))
            fig_bar.add_trace(go.Bar(
                name='Minimum Stock',
                x=df_stock['name'],
                y=df_stock['min_stock'],
                marker_color='red',
                opacity=0.7
            ))
            
            fig_bar.update_layout(
                title="Stock Levels vs Minimum Stock",
                xaxis_title="Items",
                yaxis_title="Quantity",
                barmode='group'
            )
            st.plotly_chart(fig_bar, use_container_width=True)
    
    # Low stock alerts
    if low_stock:
        st.warning(f"⚠️ {len(low_stock)} items are below minimum stock levels!")
        with st.expander("View Low Stock Items"):
            df_low_stock = pd.DataFrame(low_stock)
            st.dataframe(
                df_low_stock[['name', 'category', 'quantity', 'min_stock']],
                use_container_width=True
            )


def inventory_management():
    """Inventory management interface."""
    st.header("📋 Inventory Management")
    
    tab1, tab2, tab3, tab4 = st.tabs(["View Items", "Add Item", "Edit Item", "Delete Item"])
    
    with tab1:
        st.subheader("Current Inventory")
        
        # Search and filter options
        col1, col2 = st.columns(2)
        with col1:
            search_term = st.text_input("Search by name:")
        with col2:
            categories = ["All"] + get_categories()
            selected_category = st.selectbox("Filter by category:", categories)
        
        # Get items based on filters
        items = get_all_items()
        
        if search_term:
            items = search_items(search_term, 'name')
        
        if selected_category != "All":
            items = [item for item in items if item['category'] == selected_category]
        
        if items:
            df = pd.DataFrame(items)
            df['value'] = df['quantity'] * df['price']
            df['price'] = df['price'].apply(lambda x: f"${x:.2f}")
            df['value'] = df['value'].apply(lambda x: f"${x:.2f}")
            
            st.dataframe(
                df[['id', 'name', 'category', 'quantity', 'price', 'value', 'min_stock']],
                use_container_width=True,
                column_config={
                    'id': 'Item ID',
                    'name': 'Name',
                    'category': 'Category',
                    'quantity': 'Quantity',
                    'price': 'Price',
                    'value': 'Total Value',
                    'min_stock': 'Min Stock'
                }
            )
        else:
            st.info("No items found matching your criteria.")
    
    with tab2:
        st.subheader("Add New Item")
        
        with st.form("add_item_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Item Name*")
                category = st.text_input("Category*")
                price = st.number_input("Price*", min_value=0.01, step=0.01)
            
            with col2:
                quantity = st.number_input("Initial Quantity", min_value=0, step=1)
                min_stock = st.number_input("Minimum Stock Level", min_value=0, step=1, value=5)
                description = st.text_area("Description")
            
            submitted = st.form_submit_button("Add Item")
            
            if submitted:
                if name and category and price > 0:
                    # Check if item already exists
                    if find_item_by_name(name):
                        st.error("❌ Item with this name already exists!")
                    else:
                        # Validate data
                        is_valid, error_msg = validate_item_data(
                            name, category, str(price), str(quantity), str(min_stock)
                        )
                        
                        if is_valid:
                            item = create_item(name, category, price, quantity, description, min_stock)
                            if add_item_to_inventory(item):
                                st.success(f"✅ Successfully added '{name}' to inventory!")
                                st.rerun()
                            else:
                                st.error("❌ Failed to add item to inventory")
                        else:
                            st.error(f"❌ {error_msg}")
                else:
                    st.error("❌ Please fill in all required fields (marked with *)")
    
    with tab3:
        st.subheader("Edit Item")
        
        items = get_all_items()
        if items:
            item_options = {f"{item['name']} ({item['id']})": item['id'] for item in items}
            selected_item = st.selectbox("Select item to edit:", list(item_options.keys()))
            
            if selected_item:
                item_id = item_options[selected_item]
                item = find_item_by_id(item_id)
                
                if item:
                    with st.form("edit_item_form"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            new_name = st.text_input("Name", value=item['name'])
                            new_category = st.text_input("Category", value=item['category'])
                            new_price = st.number_input("Price", value=float(item['price']), min_value=0.01, step=0.01)
                        
                        with col2:
                            new_min_stock = st.number_input("Minimum Stock", value=int(item['min_stock']), min_value=0, step=1)
                            new_description = st.text_area("Description", value=item.get('description', ''))
                        
                        submitted = st.form_submit_button("Update Item")
                        
                        if submitted:
                            updates = {}
                            if new_name != item['name']:
                                # Check if new name already exists
                                existing = find_item_by_name(new_name)
                                if existing and existing['id'] != item_id:
                                    st.error("❌ An item with this name already exists!")
                                    st.stop()
                                updates['name'] = new_name
                            
                            if new_category != item['category']:
                                updates['category'] = new_category
                            if new_price != item['price']:
                                updates['price'] = new_price
                            if new_min_stock != item['min_stock']:
                                updates['min_stock'] = new_min_stock
                            if new_description != item.get('description', ''):
                                updates['description'] = new_description
                            
                            if updates:
                                if update_item(item_id, updates):
                                    st.success("✅ Item updated successfully!")
                                    st.rerun()
                                else:
                                    st.error("❌ Failed to update item")
                            else:
                                st.info("No changes detected")
        else:
            st.info("No items available to edit.")
    
    with tab4:
        st.subheader("Delete Item")
        
        items = get_all_items()
        if items:
            item_options = {f"{item['name']} ({item['id']})": item['id'] for item in items}
            selected_item = st.selectbox("Select item to delete:", list(item_options.keys()))
            
            if selected_item:
                item_id = item_options[selected_item]
                item = find_item_by_id(item_id)
                
                if item:
                    st.info(f"**Item Details:**\n"
                           f"- Name: {item['name']}\n"
                           f"- Category: {item['category']}\n"
                           f"- Current Stock: {item['quantity']}")
                    
                    if st.button("🗑️ Delete Item", type="secondary"):
                        if delete_item(item_id):
                            st.success("✅ Item deleted successfully!")
                            st.rerun()
                        else:
                            st.error("❌ Failed to delete item")
        else:
            st.info("No items available to delete.")


def transaction_management():
    """Transaction management interface."""
    st.header("💰 Transaction Management")
    
    tab1, tab2, tab3 = st.tabs(["Purchase (Stock In)", "Sale (Stock Out)", "Transaction History"])
    
    with tab1:
        st.subheader("Purchase Items (Stock In)")
        
        items = get_all_items()
        if items:
            with st.form("purchase_form"):
                item_options = {f"{item['name']} ({item['id']})": item['id'] for item in items}
                selected_item = st.selectbox("Select item:", list(item_options.keys()))
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    quantity = st.number_input("Quantity to purchase", min_value=1, step=1)
                with col2:
                    unit_price = st.number_input("Unit price", min_value=0.01, step=0.01)
                with col3:
                    total_cost = quantity * unit_price
                    st.metric("Total Cost", format_currency(total_cost))
                
                notes = st.text_area("Notes (optional)")
                
                submitted = st.form_submit_button("Process Purchase")
                
                if submitted and selected_item:
                    item_id = item_options[selected_item]
                    
                    # Validate transaction data
                    is_valid, error_msg = validate_transaction_data(str(quantity), str(unit_price))
                    
                    if is_valid:
                        success, message = process_purchase(item_id, quantity, unit_price, notes)
                        if success:
                            st.success(f"✅ {message}")
                            st.rerun()
                        else:
                            st.error(f"❌ {message}")
                    else:
                        st.error(f"❌ {error_msg}")
        else:
            st.info("No items available for purchase.")
    
    with tab2:
        st.subheader("Sell Items (Stock Out)")
        
        items = [item for item in get_all_items() if item['quantity'] > 0]
        if items:
            with st.form("sale_form"):
                item_options = {f"{item['name']} - Available: {item['quantity']} ({item['id']})": item['id'] for item in items}
                selected_item = st.selectbox("Select item:", list(item_options.keys()))
                
                if selected_item:
                    item_id = item_options[selected_item]
                    item = find_item_by_id(item_id)
                    max_quantity = item['quantity'] if item else 0
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        quantity = st.number_input("Quantity to sell", min_value=1, max_value=max_quantity, step=1)
                    with col2:
                        unit_price = st.number_input("Unit price", min_value=0.01, step=0.01, value=float(item['price']) if item else 0.01)
                    with col3:
                        total_revenue = quantity * unit_price
                        st.metric("Total Revenue", format_currency(total_revenue))
                    
                    notes = st.text_area("Notes (optional)")
                    
                    submitted = st.form_submit_button("Process Sale")
                    
                    if submitted:
                        # Validate transaction data
                        is_valid, error_msg = validate_transaction_data(str(quantity), str(unit_price))
                        
                        if is_valid:
                            success, message = process_sale(item_id, quantity, unit_price, notes)
                            if success:
                                st.success(f"✅ {message}")
                                st.rerun()
                            else:
                                st.error(f"❌ {message}")
                        else:
                            st.error(f"❌ {error_msg}")
        else:
            st.info("No items with available stock for sale.")
    
    with tab3:
        st.subheader("Transaction History")
        
        transactions = get_all_transactions()
        
        if transactions:
            # Transaction summary
            totals = calculate_transaction_totals()
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Transactions", len(transactions))
            with col2:
                st.metric("Total Sales", f"${totals['total_sales_amount']:.2f}")
            with col3:
                st.metric("Total Purchases", f"${totals['total_purchases_amount']:.2f}")
            with col4:
                st.metric("Net Revenue", f"${totals['net_amount']:.2f}")
            
            # Transaction data
            df_transactions = pd.DataFrame(transactions)
            df_transactions['date'] = pd.to_datetime(df_transactions['timestamp']).dt.date
            df_transactions['total_amount'] = df_transactions['total_amount'].apply(lambda x: f"${x:.2f}")
            df_transactions['unit_price'] = df_transactions['unit_price'].apply(lambda x: f"${x:.2f}")
            
            st.dataframe(
                df_transactions[['id', 'item_id', 'type', 'quantity', 'unit_price', 'total_amount', 'date', 'notes']],
                use_container_width=True,
                column_config={
                    'id': 'Transaction ID',
                    'item_id': 'Item ID',
                    'type': 'Type',
                    'quantity': 'Quantity',
                    'unit_price': 'Unit Price',
                    'total_amount': 'Total Amount',
                    'date': 'Date',
                    'notes': 'Notes'
                }
            )
            
            # Transaction trends chart
            if len(transactions) > 1:
                df_trends = pd.DataFrame(transactions)
                df_trends['date'] = pd.to_datetime(df_trends['timestamp']).dt.date
                
                daily_sales = df_trends[df_trends['type'] == 'sale'].groupby('date')['total_amount'].sum().reset_index()
                daily_purchases = df_trends[df_trends['type'] == 'purchase'].groupby('date')['total_amount'].sum().reset_index()
                
                fig_trends = go.Figure()
                
                if not daily_sales.empty:
                    fig_trends.add_trace(go.Scatter(
                        x=daily_sales['date'],
                        y=daily_sales['total_amount'],
                        mode='lines+markers',
                        name='Sales',
                        line=dict(color='green')
                    ))
                
                if not daily_purchases.empty:
                    fig_trends.add_trace(go.Scatter(
                        x=daily_purchases['date'],
                        y=daily_purchases['total_amount'],
                        mode='lines+markers',
                        name='Purchases',
                        line=dict(color='red')
                    ))
                
                fig_trends.update_layout(
                    title="Daily Transaction Trends",
                    xaxis_title="Date",
                    yaxis_title="Amount ($)",
                    hovermode='x unified'
                )
                
                st.plotly_chart(fig_trends, use_container_width=True)
        else:
            st.info("No transactions found.")


def reports_page():
    """Reports and analytics page."""
    st.header("📊 Reports & Analytics")
    
    tab1, tab2, tab3 = st.tabs(["Inventory Reports", "Financial Reports", "Export Data"])
    
    with tab1:
        st.subheader("Inventory Analysis")
        
        items = get_all_items()
        if items:
            df_items = pd.DataFrame(items)
            
            # Category analysis
            st.write("**Inventory by Category**")
            category_stats = df_items.groupby('category').agg({
                'quantity': 'sum',
                'price': lambda x: (x * df_items.loc[x.index, 'quantity']).sum()
            }).reset_index()
            category_stats.columns = ['Category', 'Total Quantity', 'Total Value']
            category_stats['Total Value'] = category_stats['Total Value'].apply(lambda x: f"${x:.2f}")
            
            st.dataframe(category_stats, use_container_width=True)
            
            # Low stock analysis
            low_stock = get_low_stock_items()
            if low_stock:
                st.write("**Low Stock Alert**")
                df_low_stock = pd.DataFrame(low_stock)
                df_low_stock['needed'] = df_low_stock['min_stock'] - df_low_stock['quantity']
                st.dataframe(
                    df_low_stock[['name', 'category', 'quantity', 'min_stock', 'needed']],
                    use_container_width=True
                )
            else:
                st.success("✅ All items are above minimum stock levels!")
        else:
            st.info("No inventory data available.")
    
    with tab2:
        st.subheader("Financial Analysis")
        
        transactions = get_all_transactions()
        if transactions:
            df_trans = pd.DataFrame(transactions)
            
            # Monthly analysis
            df_trans['month'] = pd.to_datetime(df_trans['timestamp']).dt.to_period('M')
            monthly_stats = df_trans.groupby(['month', 'type'])['total_amount'].sum().unstack(fill_value=0)
            
            if not monthly_stats.empty:
                st.write("**Monthly Financial Summary**")
                st.dataframe(monthly_stats.style.format("${:.2f}"), use_container_width=True)
                
                # Profit/Loss chart
                if 'sale' in monthly_stats.columns and 'purchase' in monthly_stats.columns:
                    monthly_stats['profit_loss'] = monthly_stats['sale'] - monthly_stats['purchase']
                    
                    fig_profit = px.bar(
                        x=monthly_stats.index.astype(str),
                        y=monthly_stats['profit_loss'],
                        title="Monthly Profit/Loss",
                        labels={'x': 'Month', 'y': 'Profit/Loss ($)'},
                        color=monthly_stats['profit_loss'],
                        color_continuous_scale=['red', 'white', 'green']
                    )
                    st.plotly_chart(fig_profit, use_container_width=True)
        else:
            st.info("No transaction data available.")
    
    with tab3:
        st.subheader("Export Data")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📄 Export Inventory to CSV"):
                from modules.reports import export_inventory_to_csv
                if export_inventory_to_csv():
                    st.success("✅ Inventory exported to inventory_export.csv")
                else:
                    st.error("❌ Failed to export inventory data")
        
        with col2:
            if st.button("📄 Export Transactions to CSV"):
                from modules.reports import export_transactions_to_csv
                if export_transactions_to_csv():
                    st.success("✅ Transactions exported to transactions_export.csv")
                else:
                    st.error("❌ Failed to export transaction data")
        
        # Download sample data
        st.write("**Sample Data Files:**")
        items = get_all_items()
        transactions = get_all_transactions()
        
        if items:
            df_items = pd.DataFrame(items)
            csv_items = df_items.to_csv(index=False)
            st.download_button(
                label="📥 Download Inventory Data",
                data=csv_items,
                file_name="inventory_data.csv",
                mime="text/csv"
            )
        
        if transactions:
            df_trans = pd.DataFrame(transactions)
            csv_trans = df_trans.to_csv(index=False)
            st.download_button(
                label="📥 Download Transaction Data",
                data=csv_trans,
                file_name="transaction_data.csv",
                mime="text/csv"
            )


def main():
    """Main Streamlit application."""
    load_custom_css()
    
    # Sidebar navigation
    st.sidebar.title("🗂️ Navigation")
    
    pages = {
        "📊 Dashboard": display_dashboard,
        "📋 Inventory": inventory_management,
        "💰 Transactions": transaction_management,
        "📈 Reports": reports_page
    }
    
    selected_page = st.sidebar.selectbox("Choose a page:", list(pages.keys()))
    
    # System info in sidebar
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 System Info")
    
    summary = get_inventory_summary()
    st.sidebar.metric("Total Items", summary['total_items'])
    st.sidebar.metric("Total Value", format_currency(summary['total_value']))
    
    low_stock_count = len(get_low_stock_items())
    if low_stock_count > 0:
        st.sidebar.error(f"⚠️ {low_stock_count} low stock items")
    else:
        st.sidebar.success("✅ Stock levels OK")
    
    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Stock Control System**")
    st.sidebar.markdown("*Functional Programming Project*")
    st.sidebar.markdown(f"*Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*")
    
    # Display selected page
    pages[selected_page]()


if __name__ == "__main__":
    main()
