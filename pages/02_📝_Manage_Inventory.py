"""
Inventory Management Page - Add, Edit, Search, and Delete Items
"""

import streamlit as st
import pandas as pd
import sys
import os

# Add the modules directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.inventory import (
    create_item, add_item_to_inventory, find_item_by_id, find_item_by_name,
    search_items, get_all_items, update_item, delete_item, validate_item_data,
    get_categories
)
from modules.utils import format_currency

st.set_page_config(page_title="Manage Inventory", page_icon="📝", layout="wide")

def main():
    st.title("📝 Inventory Management")
    st.markdown("Comprehensive inventory item management system")
    
    # Create tabs for different operations
    tab1, tab2, tab3, tab4 = st.tabs(["➕ Add Item", "🔍 Search & Edit", "👁️ View All", "🗑️ Delete Item"])
    
    with tab1:
        add_item_section()
    
    with tab2:
        search_edit_section()
    
    with tab3:
        view_all_section()
    
    with tab4:
        delete_item_section()

def add_item_section():
    """Add new item to inventory."""
    st.subheader("Add New Item to Inventory")
    
    with st.form("add_item_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Item Name *", help="Enter a unique name for the item")
            category = st.text_input("Category *", help="Product category (e.g., Electronics, Office Supplies)")
            price = st.number_input("Price ($) *", min_value=0.01, format="%.2f", help="Unit price in dollars")
        
        with col2:
            quantity = st.number_input("Initial Quantity", min_value=0, value=0, help="Starting stock quantity")
            min_stock = st.number_input("Minimum Stock Level", min_value=0, value=5, help="Alert threshold for low stock")
            description = st.text_area("Description", help="Optional item description")
        
        submit = st.form_submit_button("Add Item to Inventory", type="primary")
        
        if submit:
            if name and category and price > 0:
                # Check if item already exists
                if find_item_by_name(name):
                    st.error(f"❌ Item '{name}' already exists in inventory!")
                else:
                    is_valid, error_msg = validate_item_data(name, category, str(price), str(quantity), str(min_stock))
                    if is_valid:
                        item = create_item(name, category, price, quantity, description, min_stock)
                        if add_item_to_inventory(item):
                            st.success(f"✅ Successfully added '{name}' to inventory! (ID: {item['id']})")
                        else:
                            st.error("❌ Failed to add item to inventory")
                    else:
                        st.error(f"❌ Validation Error: {error_msg}")
            else:
                st.error("❌ Please fill in all required fields marked with *")

def search_edit_section():
    """Search and edit existing items."""
    st.subheader("Search & Edit Items")
    
    # Search controls
    col1, col2 = st.columns([3, 1])
    with col1:
        search_term = st.text_input("🔍 Search by name or category", placeholder="Enter search term...")
    with col2:
        search_field = st.selectbox("Search in", ["name", "category"])
    
    if search_term:
        results = search_items(search_term, search_field)
        
        if results:
            st.success(f"Found {len(results)} item(s) matching '{search_term}'")
            
            for item in results:
                with st.expander(f"📦 {item['name']} - {item['category']} (Stock: {item['quantity']})"):
                    edit_item_form(item)
        else:
            st.info("No items found matching your search criteria")
    else:
        st.info("Enter a search term to find items")

def edit_item_form(item):
    """Form for editing an item."""
    with st.form(f"edit_form_{item['id']}"):
        col1, col2 = st.columns(2)
        
        with col1:
            new_name = st.text_input("Name", value=item['name'])
            new_category = st.text_input("Category", value=item['category'])
            new_price = st.number_input("Price", value=float(item['price']), min_value=0.01, format="%.2f")
        
        with col2:
            new_min_stock = st.number_input("Min Stock", value=int(item['min_stock']), min_value=0)
            new_description = st.text_area("Description", value=item.get('description', ''))
        
        # Current info
        st.info(f"📊 Current Stock: {item['quantity']} | Total Value: {format_currency(item['quantity'] * item['price'])} | ID: {item['id']}")
        
        col_update, col_cancel = st.columns([1, 1])
        
        with col_update:
            update_submit = st.form_submit_button("💾 Update Item", type="primary")
        
        if update_submit:
            # Check if name is changing and already exists
            if new_name != item['name'] and find_item_by_name(new_name):
                st.error("❌ An item with this name already exists!")
            else:
                updates = {
                    'name': new_name,
                    'category': new_category,
                    'price': new_price,
                    'min_stock': new_min_stock,
                    'description': new_description
                }
                
                if update_item(item['id'], updates):
                    st.success("✅ Item updated successfully!")
                    st.rerun()
                else:
                    st.error("❌ Failed to update item")

def view_all_section():
    """View all inventory items."""
    st.subheader("All Inventory Items")
    
    items = get_all_items()
    
    if items:
        # Display and filter options
        col1, col2, col3 = st.columns(3)
        
        with col1:
            sort_by = st.selectbox("Sort by", ["name", "category", "quantity", "price", "total_value"], key="sort_view_all")
        
        with col2:
            sort_order = st.selectbox("Order", ["Ascending", "Descending"], key="order_view_all")
        
        with col3:
            categories = get_categories()
            filter_category = st.selectbox("Filter by category", ["All"] + categories, key="filter_view_all")
        
        # Process data
        df = pd.DataFrame(items)
        df['total_value'] = df['quantity'] * df['price']
        
        # Apply filters
        if filter_category != "All":
            df = df[df['category'] == filter_category]
        
        # Apply sorting
        df = df.sort_values(sort_by, ascending=(sort_order == "Ascending"))
        
        # Display summary metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Items Displayed", len(df))
        with col2:
            st.metric("Total Quantity", int(df['quantity'].sum()))
        with col3:
            st.metric("Total Value", format_currency(df['total_value'].sum()))
        with col4:
            avg_price = df['price'].mean()
            st.metric("Average Price", format_currency(avg_price))
        
        # Display table
        display_df = df[['id', 'name', 'category', 'quantity', 'price', 'total_value', 'min_stock']].copy()
        display_df['price'] = display_df['price'].apply(lambda x: f"${x:.2f}")
        display_df['total_value'] = display_df['total_value'].apply(lambda x: f"${x:.2f}")
        
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "id": "ID",
                "name": "Item Name",
                "category": "Category",
                "quantity": "Stock Qty",
                "price": "Unit Price",
                "total_value": "Total Value",
                "min_stock": "Min Stock"
            }
        )
        
        # Export option
        if st.button("📥 Export to CSV"):
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"inventory_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    else:
        st.info("📭 No items in inventory. Use the 'Add Item' tab to get started!")

def delete_item_section():
    """Delete items from inventory."""
    st.subheader("Delete Item from Inventory")
    st.warning("⚠️ **Warning**: This action cannot be undone!")
    
    items = get_all_items()
    
    if items:
        # Create selection options
        item_options = {f"{item['name']} ({item['category']}) - ID: {item['id']}": item['id'] for item in items}
        
        selected_option = st.selectbox(
            "Select item to delete",
            [""] + list(item_options.keys()),
            help="Choose the item you want to permanently remove from inventory"
        )
        
        if selected_option:
            item_id = item_options[selected_option]
            item = find_item_by_id(item_id)
            
            if item:
                # Display item details
                st.markdown("### Item Details")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Name:** {item['name']}")
                    st.write(f"**Category:** {item['category']}")
                    st.write(f"**Current Stock:** {item['quantity']} units")
                
                with col2:
                    st.write(f"**Unit Price:** {format_currency(item['price'])}")
                    st.write(f"**Total Value:** {format_currency(item['quantity'] * item['price'])}")
                    st.write(f"**ID:** {item['id']}")
                
                # Confirmation
                st.markdown("### Confirmation")
                
                confirm_name = st.text_input(
                    f"Type the item name '{item['name']}' to confirm deletion:",
                    help="This is a safety measure to prevent accidental deletions"
                )
                
                if confirm_name == item['name']:
                    if st.button("🗑️ Permanently Delete Item", type="secondary"):
                        if delete_item(item_id):
                            st.success(f"✅ Item '{item['name']}' has been permanently deleted from inventory!")
                            st.rerun()
                        else:
                            st.error("❌ Failed to delete item")
                elif confirm_name:
                    st.error("❌ Item name doesn't match. Please type the exact name.")
    else:
        st.info("📭 No items available to delete.")

if __name__ == "__main__":
    main()
