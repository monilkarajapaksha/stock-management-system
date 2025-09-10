"""
Reports Page - Generate and Export Comprehensive Reports
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys
import os

# Add the modules directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.inventory import get_all_items, get_low_stock_items, get_categories, get_inventory_summary
from modules.transactions import get_all_transactions, calculate_transaction_totals, get_transaction_summary_by_item
from modules.reports import (
    generate_inventory_report, generate_low_stock_report, generate_transaction_history_report,
    generate_financial_summary_report, export_inventory_to_csv, export_transactions_to_csv
)
from modules.utils import format_currency

st.set_page_config(page_title="Reports", page_icon="📋", layout="wide")

def main():
    st.title("📋 Reports & Analytics")
    st.markdown("Generate comprehensive reports and export data for analysis")
    
    # Create tabs for different report types
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Business Overview", 
        "📈 Financial Analysis", 
        "⚠️ Stock Alerts", 
        "📄 Detailed Reports",
        "📥 Export Data"
    ])
    
    with tab1:
        business_overview_section()
    
    with tab2:
        financial_analysis_section()
    
    with tab3:
        stock_alerts_section()
    
    with tab4:
        detailed_reports_section()
    
    with tab5:
        export_data_section()

def business_overview_section():
    """Business overview with key metrics and visualizations."""
    st.subheader("📊 Business Overview Dashboard")
    
    # Get summary data
    summary = get_inventory_summary()
    transaction_totals = calculate_transaction_totals()
    items = get_all_items()
    transactions = get_all_transactions()
    
    # Key Performance Indicators
    st.markdown("### 🎯 Key Performance Indicators")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Items", summary['total_items'])
        st.metric("Active Categories", summary['categories'])
    
    with col2:
        st.metric("Total Stock Value", format_currency(summary['total_value']))
        st.metric("Total Stock Quantity", summary['total_quantity'])
    
    with col3:
        st.metric("Total Transactions", transaction_totals['total_sales_count'] + transaction_totals['total_purchases_count'])
        st.metric("Low Stock Items", summary['low_stock_items'])
    
    with col4:
        net_revenue = transaction_totals['net_amount']
        st.metric("Net Revenue", format_currency(net_revenue))
        if transaction_totals['total_sales_count'] > 0:
            avg_sale = transaction_totals['total_sales_amount'] / transaction_totals['total_sales_count']
            st.metric("Avg Sale Value", format_currency(avg_sale))
        else:
            st.metric("Avg Sale Value", "$0.00")
    
    if items:
        # Inventory composition
        st.markdown("### 📊 Inventory Composition")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Value by category
            df = pd.DataFrame(items)
            df['total_value'] = df['quantity'] * df['price']
            category_summary = df.groupby('category').agg({
                'total_value': 'sum',
                'quantity': 'sum'
            }).reset_index()
            
            fig = px.pie(
                category_summary,
                values='total_value',
                names='category',
                title="Inventory Value by Category"
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Top items by value
            df_top = df.nlargest(10, 'total_value')
            fig = px.bar(
                df_top,
                x='total_value',
                y='name',
                orientation='h',
                title="Top 10 Items by Total Value"
            )
            fig.update_layout(yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig, use_container_width=True)
    
    if transactions:
        # Transaction trends
        st.markdown("### 📈 Transaction Trends")
        
        df_trans = pd.DataFrame(transactions)
        df_trans['timestamp'] = pd.to_datetime(df_trans['timestamp'])
        df_trans['date'] = df_trans['timestamp'].dt.date
        
        # Daily transaction summary
        daily_summary = df_trans.groupby(['date', 'type']).agg({
            'total_amount': 'sum',
            'quantity': 'sum'
        }).reset_index()
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.line(
                daily_summary,
                x='date',
                y='total_amount',
                color='type',
                title="Daily Transaction Amounts",
                markers=True
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            transaction_counts = df_trans['type'].value_counts().reset_index()
            transaction_counts.columns = ['type', 'count']
            
            fig = px.bar(
                transaction_counts,
                x='type',
                y='count',
                title="Transaction Count by Type",
                color='type'
            )
            st.plotly_chart(fig, use_container_width=True)

def financial_analysis_section():
    """Detailed financial analysis and profitability."""
    st.subheader("📈 Financial Analysis")
    
    transactions = get_all_transactions()
    transaction_totals = calculate_transaction_totals()
    
    if transactions:
        # Financial summary
        st.markdown("### 💰 Financial Summary")
        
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
            net_revenue = transaction_totals['net_amount']
            st.metric(
                "Net Revenue",
                format_currency(net_revenue),
                delta_color="normal" if net_revenue >= 0 else "inverse"
            )
        
        # Revenue analysis
        df_trans = pd.DataFrame(transactions)
        df_trans['timestamp'] = pd.to_datetime(df_trans['timestamp'])
        df_trans['month'] = df_trans['timestamp'].dt.to_period('M').astype(str)
        
        # Monthly revenue trends
        st.markdown("### 📊 Revenue Trends")
        
        monthly_summary = df_trans.groupby(['month', 'type'])['total_amount'].sum().reset_index()
        
        fig = px.bar(
            monthly_summary,
            x='month',
            y='total_amount',
            color='type',
            title="Monthly Revenue: Sales vs Purchases",
            barmode='group'
        )
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)
        
        # Item performance analysis
        st.markdown("### 🏆 Item Performance Analysis")
        
        item_summary = get_transaction_summary_by_item()
        
        if item_summary:
            df_item_perf = pd.DataFrame(item_summary)
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Top selling items by revenue
                top_revenue = df_item_perf.nlargest(10, 'total_sales_amount')
                fig = px.bar(
                    top_revenue,
                    x='total_sales_amount',
                    y='item_name',
                    orientation='h',
                    title="Top 10 Items by Sales Revenue"
                )
                fig.update_layout(yaxis={'categoryorder': 'total ascending'})
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Top selling items by quantity
                top_quantity = df_item_perf.nlargest(10, 'total_sold')
                fig = px.bar(
                    top_quantity,
                    x='total_sold',
                    y='item_name',
                    orientation='h',
                    title="Top 10 Items by Quantity Sold"
                )
                fig.update_layout(yaxis={'categoryorder': 'total ascending'})
                st.plotly_chart(fig, use_container_width=True)
            
            # Profitability analysis
            st.markdown("### 💎 Profitability Analysis")
            
            df_item_perf['gross_profit'] = df_item_perf['total_sales_amount'] - df_item_perf['total_purchases_amount']
            df_item_perf['profit_margin'] = (df_item_perf['gross_profit'] / df_item_perf['total_sales_amount'] * 100).fillna(0)
            
            # Only show items with sales
            profitable_items = df_item_perf[df_item_perf['total_sales_amount'] > 0].copy()
            
            if not profitable_items.empty:
                profitable_items = profitable_items.sort_values('gross_profit', ascending=False).head(10)
                
                fig = px.scatter(
                    profitable_items,
                    x='total_sales_amount',
                    y='gross_profit',
                    size='total_sold',
                    hover_name='item_name',
                    title="Sales Revenue vs Gross Profit (Bubble size = Quantity Sold)",
                    color='profit_margin',
                    color_continuous_scale='RdYlGn'
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Profitability table
                display_cols = ['item_name', 'total_sold', 'total_sales_amount', 'total_purchases_amount', 'gross_profit', 'profit_margin']
                profitable_display = profitable_items[display_cols].copy()
                profitable_display['total_sales_amount'] = profitable_display['total_sales_amount'].apply(format_currency)
                profitable_display['total_purchases_amount'] = profitable_display['total_purchases_amount'].apply(format_currency)
                profitable_display['gross_profit'] = profitable_display['gross_profit'].apply(format_currency)
                profitable_display['profit_margin'] = profitable_display['profit_margin'].apply(lambda x: f"{x:.1f}%")
                
                st.dataframe(
                    profitable_display,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "item_name": "Item",
                        "total_sold": "Qty Sold",
                        "total_sales_amount": "Sales Revenue",
                        "total_purchases_amount": "Purchase Cost",
                        "gross_profit": "Gross Profit",
                        "profit_margin": "Profit Margin %"
                    }
                )
    else:
        st.info("📭 No transaction data available for financial analysis.")

def stock_alerts_section():
    """Stock level alerts and warnings."""
    st.subheader("⚠️ Stock Alerts & Warnings")
    
    items = get_all_items()
    low_stock_items = get_low_stock_items()
    
    # Low stock alerts
    if low_stock_items:
        st.error(f"🚨 **URGENT**: {len(low_stock_items)} items are below minimum stock level!")
        
        df_low = pd.DataFrame(low_stock_items)
        df_low['shortage'] = df_low['min_stock'] - df_low['quantity']
        df_low['urgency_score'] = df_low['shortage'] / df_low['min_stock']
        
        # Urgency visualization
        fig = px.bar(
            df_low.sort_values('urgency_score', ascending=False),
            x='name',
            y='shortage',
            color='urgency_score',
            title="Stock Shortage by Item (Sorted by Urgency)",
            color_continuous_scale='Reds',
            hover_data=['quantity', 'min_stock']
        )
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)
        
        # Low stock table
        display_df = df_low[['name', 'category', 'quantity', 'min_stock', 'shortage']].copy()
        display_df = display_df.sort_values('shortage', ascending=False)
        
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
        
        # Quick reorder suggestions
        st.markdown("### 🛒 Quick Reorder Suggestions")
        total_reorder_cost = 0
        
        for _, item in df_low.iterrows():
            reorder_qty = item['shortage'] * 2  # Suggest ordering 2x the shortage
            estimated_cost = reorder_qty * item['price']  # Using current price as estimate
            total_reorder_cost += estimated_cost
            
            st.write(f"**{item['name']}**: Order {reorder_qty} units (Est. cost: {format_currency(estimated_cost)})")
        
        st.info(f"💰 Total estimated reorder cost: {format_currency(total_reorder_cost)}")
    else:
        st.success("✅ **All Good!** All items are above minimum stock levels.")
    
    # Zero stock items
    if items:
        zero_stock_items = [item for item in items if item['quantity'] == 0]
        
        if zero_stock_items:
            st.warning(f"📦 **Out of Stock**: {len(zero_stock_items)} items have zero inventory!")
            
            df_zero = pd.DataFrame(zero_stock_items)
            st.dataframe(
                df_zero[['name', 'category', 'price', 'min_stock']],
                use_container_width=True,
                hide_index=True,
                column_config={
                    "name": "Item Name",
                    "category": "Category", 
                    "price": "Unit Price",
                    "min_stock": "Target Stock"
                }
            )
        else:
            st.success("✅ No items are completely out of stock.")
        
        # Stock distribution analysis
        st.markdown("### 📊 Stock Level Distribution")
        
        df_items = pd.DataFrame(items)
        df_items['stock_status'] = df_items.apply(
            lambda x: 'Out of Stock' if x['quantity'] == 0 
            else 'Low Stock' if x['quantity'] <= x['min_stock']
            else 'Normal Stock' if x['quantity'] <= x['min_stock'] * 2
            else 'High Stock', axis=1
        )
        
        stock_distribution = df_items['stock_status'].value_counts().reset_index()
        stock_distribution.columns = ['status', 'count']
        
        fig = px.pie(
            stock_distribution,
            values='count',
            names='status',
            title="Stock Status Distribution",
            color_discrete_map={
                'Out of Stock': '#FF4B4B',
                'Low Stock': '#FFA500', 
                'Normal Stock': '#90EE90',
                'High Stock': '#32CD32'
            }
        )
        st.plotly_chart(fig, use_container_width=True)

def detailed_reports_section():
    """Generate and display detailed text reports."""
    st.subheader("📄 Detailed Reports")
    
    report_type = st.selectbox(
        "Select Report Type",
        [
            "Complete Inventory Report",
            "Low Stock Alert Report", 
            "Transaction History Report",
            "Financial Summary Report"
        ]
    )
    
    if st.button("📋 Generate Report", type="primary"):
        with st.spinner("Generating report..."):
            if report_type == "Complete Inventory Report":
                report = generate_inventory_report()
            elif report_type == "Low Stock Alert Report":
                report = generate_low_stock_report()
            elif report_type == "Transaction History Report":
                report = generate_transaction_history_report()
            elif report_type == "Financial Summary Report":
                report = generate_financial_summary_report()
            
            st.markdown("### 📋 Generated Report")
            st.text(report)
            
            # Download option
            st.download_button(
                label="📥 Download Report",
                data=report,
                file_name=f"{report_type.replace(' ', '_').lower()}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
    
    # Item-specific transaction history
    st.markdown("### 🔍 Item-Specific Reports")
    
    items = get_all_items()
    if items:
        item_options = {item['name']: item['id'] for item in items}
        selected_item = st.selectbox("Select Item for Transaction History", [""] + list(item_options.keys()))
        
        if selected_item:
            item_id = item_options[selected_item]
            
            if st.button("📋 Generate Item Report"):
                with st.spinner("Generating item report..."):
                    report = generate_transaction_history_report(item_id)
                    st.markdown("### 📋 Item Transaction Report")
                    st.text(report)
                    
                    st.download_button(
                        label="📥 Download Item Report",
                        data=report,
                        file_name=f"item_report_{selected_item}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                        mime="text/plain"
                    )

def export_data_section():
    """Export data in various formats."""
    st.subheader("📥 Export Data")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📦 Inventory Data Export")
        
        if st.button("📄 Export Inventory to CSV", use_container_width=True):
            if export_inventory_to_csv():
                st.success("✅ Inventory data exported successfully!")
                st.info("📁 File saved as: data/inventory_export.csv")
            else:
                st.error("❌ Failed to export inventory data")
        
        # Direct download
        items = get_all_items()
        if items:
            df_items = pd.DataFrame(items)
            csv_items = df_items.to_csv(index=False)
            
            st.download_button(
                label="📥 Download Inventory CSV",
                data=csv_items,
                file_name=f"inventory_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
    
    with col2:
        st.markdown("### 💰 Transaction Data Export")
        
        if st.button("📄 Export Transactions to CSV", use_container_width=True):
            if export_transactions_to_csv():
                st.success("✅ Transaction data exported successfully!")
                st.info("📁 File saved as: data/transactions_export.csv")
            else:
                st.error("❌ Failed to export transaction data")
        
        # Direct download
        transactions = get_all_transactions()
        if transactions:
            df_trans = pd.DataFrame(transactions)
            csv_trans = df_trans.to_csv(index=False)
            
            st.download_button(
                label="📥 Download Transactions CSV", 
                data=csv_trans,
                file_name=f"transactions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
    
    # Advanced export options
    st.markdown("### 🔧 Advanced Export Options")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📊 Filtered Inventory Export**")
        
        categories = get_categories()
        selected_category = st.selectbox("Filter by Category", ["All"] + categories)
        
        if st.button("📥 Export Filtered Inventory"):
            items = get_all_items()
            if selected_category != "All":
                items = [item for item in items if item['category'] == selected_category]
            
            if items:
                df = pd.DataFrame(items)
                csv = df.to_csv(index=False)
                
                st.download_button(
                    label="Download Filtered CSV",
                    data=csv,
                    file_name=f"inventory_{selected_category}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            else:
                st.warning("No items in selected category")
    
    with col2:
        st.markdown("**📅 Date Range Transaction Export**")
        
        col_start, col_end = st.columns(2)
        with col_start:
            start_date = st.date_input("Start Date")
        with col_end:
            end_date = st.date_input("End Date")
        
        if st.button("📥 Export Date Range"):
            transactions = get_all_transactions()
            
            # Filter by date range
            filtered_trans = []
            for trans in transactions:
                trans_date = datetime.fromisoformat(trans['timestamp']).date()
                if start_date <= trans_date <= end_date:
                    filtered_trans.append(trans)
            
            if filtered_trans:
                df = pd.DataFrame(filtered_trans)
                csv = df.to_csv(index=False)
                
                st.download_button(
                    label="Download Date Range CSV",
                    data=csv,
                    file_name=f"transactions_{start_date}_to_{end_date}.csv",
                    mime="text/csv"
                )
            else:
                st.warning("No transactions in selected date range")

if __name__ == "__main__":
    main()
