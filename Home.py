"""
Stock Control System - Streamlit Main App
"""

import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.data_manager import initialize_data_files

st.set_page_config(
    page_title="Stock Control System",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_data_files()

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #666;
        text-align: center;
        margin-bottom: 3rem;
    }
    .feature-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    .welcome-container {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 3rem;
        border-radius: 15px;
        margin: 2rem 0;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main homepage of the Stock Control System."""
    
    # Welcome header
    st.markdown("""
    <div class="welcome-container">
        <h1 class="main-header">📦 Stock Control System</h1>
        <p class="sub-header">Professional Inventory Management with Functional Programming</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Feature overview
    st.markdown("## System Features")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>Inventory Management</h3>
            <p>Add, edit, search, and delete inventory items with comprehensive validation</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3> Transaction Processing</h3>
            <p>Handle purchases (stock in) and sales (stock out) with real-time updates</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="feature-card">
            <h3>Advanced Reporting</h3>
            <p>Generate comprehensive reports with interactive charts and analytics</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Quick stats from modules
    from modules.inventory import get_inventory_summary, get_low_stock_items
    from modules.transactions import calculate_transaction_totals
    
    summary = get_inventory_summary()
    transaction_totals = calculate_transaction_totals()
    low_stock_count = len(get_low_stock_items())
    
    st.markdown("## Quick Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{summary['total_items']}</h3>
            <p>Total Items</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>${summary['total_value']:.2f}</h3>
            <p>Total Value</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{transaction_totals['total_sales_count'] + transaction_totals['total_purchases_count']}</h3>
            <p>Total Transactions</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        alert_color = "red" if low_stock_count > 0 else "green"
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="color: {alert_color};">{low_stock_count}</h3>
            <p>Low Stock Alerts</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Navigation guide
    st.markdown("## Navigation Guide")
    
    st.markdown("""
    Use the sidebar to navigate between different sections of the application. 
    Each page is organized for specific functionality:
    
    - **Home**: This welcome page with system overview
    - **Dashboard**: Real-time analytics and visual insights
    - **Manage Inventory**: Add, edit, search, and delete inventory items
    - **Transactions**: Process purchases (stock in) and sales (stock out)
    - **Reports**: Generate detailed reports and export data
    - **System Info**: Configuration and technical information
    """)
    
    # Getting started guide
    st.markdown("## Getting Started")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **For New Users:**
        1. Start with **Manage Inventory** to add your first items
        2. Use **Transactions** to record purchases and sales
        3. Monitor your business with the **Dashboard**
        4. Generate reports from the **Reports** section
        """)
    
    with col2:
        st.markdown("""
        **Sample Data Available:**
        - Pre-loaded electronic components
        - Example transactions for testing
        - Realistic pricing and categories
        - Low stock scenarios for alerts
        """)
    
    # Technical highlights
    with st.expander("🔧 Technical Architecture"):
        st.markdown("""
        **Functional Programming Principles:**
        - Pure functions with no side effects
        - Immutable data structures
        - Higher-order functions
        - Modular design with separation of concerns
        
        **Technology Stack:**
        - **Backend**: Python 3.6+ with functional modules
        - **Frontend**: Streamlit for interactive web interface
        - **Data**: Pandas for manipulation, JSON for persistence
        - **Visualization**: Plotly for interactive charts
        - **Architecture**: Multi-page application with organized structure
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; margin-top: 2rem;">
        <p><strong>Stock Control System v1.0</strong> | Mechatronics Course | Functional Programming Assignment</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
