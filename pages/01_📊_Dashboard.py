"""
Dashboard Page - Real-time Analytics and Visual Insights
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os

# Add the modules directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.inventory import get_all_items, get_inventory_summary, get_low_stock_items, get_categories
from modules.transactions import get_all_transactions, calculate_transaction_totals
from modules.utils import format_currency

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")

def main():
    st.title("📊 Dashboard")
    st.markdown("Real-time analytics and visual insights for your inventory")
    
    # Get data
    summary = get_inventory_summary()
    transaction_totals = calculate_transaction_totals()
    low_stock_items = get_low_stock_items()
    items = get_all_items()
    transactions = get_all_transactions()
    
    # Key Performance Indicators
    st.subheader("🎯 Key Performance Indicators")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Items",
            value=summary['total_items'],
            delta=None
        )
    
    with col2:
        st.metric(
            label="Total Stock Value",
            value=format_currency(summary['total_value']),
            delta=None
        )
    
    with col3:
        st.metric(
            label="Low Stock Alerts",
            value=len(low_stock_items),
            delta=None,
            delta_color="inverse"
        )
    
    with col4:
        net_revenue = transaction_totals['net_amount']
        st.metric(
            label="Net Revenue",
            value=format_currency(net_revenue),
            delta=None,
            delta_color="normal" if net_revenue >= 0 else "inverse"
        )
    
    # Visual Analytics
    if items:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Inventory Value by Category")
            df = pd.DataFrame(items)
            df['total_value'] = df['quantity'] * df['price']
            category_values = df.groupby('category')['total_value'].sum().reset_index()
            
            if not category_values.empty:
                fig = px.pie(
                    category_values, 
                    values='total_value', 
                    names='category',
                    title="Value Distribution by Category"
                )
                fig.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No category data available")
        
        with col2:
            st.subheader("📊 Stock Levels Overview")
            df_stock = df.head(10).copy()  # Top 10 items
            fig = px.bar(
                df_stock, 
                x='name', 
                y='quantity',
                title="Top 10 Items by Quantity",
                color='quantity',
                color_continuous_scale='viridis'
            )
            fig.update_xaxes(tickangle=45)
            fig.update_layout(xaxis_title="Item Name", yaxis_title="Quantity")
            st.plotly_chart(fig, use_container_width=True)
    
    # Transaction Analysis
    if transactions:
        st.subheader("💰 Transaction Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Daily transaction trends
            df_trans = pd.DataFrame(transactions)
            df_trans['timestamp'] = pd.to_datetime(df_trans['timestamp'])
            df_trans['date'] = df_trans['timestamp'].dt.date
            
            daily_summary = df_trans.groupby(['date', 'type'])['total_amount'].sum().reset_index()
            
            fig = px.line(
                daily_summary, 
                x='date', 
                y='total_amount', 
                color='type',
                title="Daily Transaction Trends",
                markers=True
            )
            fig.update_layout(xaxis_title="Date", yaxis_title="Amount ($)")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Transaction volume
            transaction_counts = df_trans['type'].value_counts().reset_index()
            transaction_counts.columns = ['type', 'count']
            
            fig = px.bar(
                transaction_counts,
                x='type',
                y='count',
                title="Transaction Volume by Type",
                color='type',
                color_discrete_map={'purchase': '#1f77b4', 'sale': '#ff7f0e'}
            )
            fig.update_layout(xaxis_title="Transaction Type", yaxis_title="Count")
            st.plotly_chart(fig, use_container_width=True)
        
        # Financial summary
        st.subheader("💵 Financial Summary")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Total Sales Revenue",
                format_currency(transaction_totals['total_sales_amount']),
                f"{transaction_totals['total_sales_count']} transactions"
            )
        
        with col2:
            st.metric(
                "Total Purchase Cost",
                format_currency(transaction_totals['total_purchases_amount']),
                f"{transaction_totals['total_purchases_count']} transactions"
            )
        
        with col3:
            if transaction_totals['total_sales_count'] > 0:
                avg_sale = transaction_totals['total_sales_amount'] / transaction_totals['total_sales_count']
                st.metric(
                    "Average Sale Value",
                    format_currency(avg_sale)
                )
            else:
                st.metric("Average Sale Value", "$0.00")
    
    # Low Stock Alerts
    if low_stock_items:
        st.subheader("⚠️ Low Stock Alerts")
        st.error(f"🚨 {len(low_stock_items)} items are below minimum stock level!")
        
        df_low_stock = pd.DataFrame(low_stock_items)
        df_low_stock['shortage'] = df_low_stock['min_stock'] - df_low_stock['quantity']
        df_low_stock['urgency_level'] = df_low_stock['shortage'] / df_low_stock['min_stock']
        
        # Create urgency chart
        fig = px.bar(
            df_low_stock.head(10), 
            x='name', 
            y='shortage', 
            color='urgency_level',
            title="Stock Shortage by Item (Most Urgent Items)",
            color_continuous_scale='Reds',
            hover_data=['quantity', 'min_stock']
        )
        fig.update_xaxes(tickangle=45)
        fig.update_layout(xaxis_title="Item Name", yaxis_title="Units Needed")
        st.plotly_chart(fig, use_container_width=True)
        
        # Display table
        st.dataframe(
            df_low_stock[['name', 'category', 'quantity', 'min_stock', 'shortage']].head(10),
            use_container_width=True
        )
    else:
        st.success("✅ All items are above minimum stock levels!")
    
    # Quick Actions
    st.subheader("⚡ Quick Actions")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📝 Add New Item", use_container_width=True):
            st.switch_page("pages/02_📝_Manage_Inventory.py")
    
    with col2:
        if st.button("💰 New Transaction", use_container_width=True):
            st.switch_page("pages/03_💰_Transactions.py")
    
    with col3:
        if st.button("📋 Generate Report", use_container_width=True):
            st.switch_page("pages/04_📋_Reports.py")
    
    with col4:
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.rerun()

if __name__ == "__main__":
    main()
