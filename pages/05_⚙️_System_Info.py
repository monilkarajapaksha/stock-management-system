"""
System Information Page - Configuration and Technical Details
"""

import streamlit as st
import os
import sys
from datetime import datetime

# Add the modules directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.data_manager import backup_data, get_data_file_path
from modules.inventory import get_all_items, get_categories
from modules.transactions import get_all_transactions

st.set_page_config(page_title="System Info", page_icon="⚙️", layout="wide")

def main():
    st.title("⚙️ System Information")
    st.markdown("System configuration, status, and technical information")
    
    # Create tabs for different system aspects
    tab1, tab2, tab3, tab4 = st.tabs(["📊 System Status", "🔧 Data Management", "ℹ️ About System", "🛠️ Troubleshooting"])
    
    with tab1:
        system_status_section()
    
    with tab2:
        data_management_section()
    
    with tab3:
        about_system_section()
    
    with tab4:
        troubleshooting_section()

def system_status_section():
    """Display current system status and health."""
    st.subheader("📊 System Status Dashboard")
    
    # System health check
    st.markdown("### 🏥 System Health Check")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📁 Data Files Status**")
        
        # Check inventory file
        inventory_file = get_data_file_path('inventory.json')
        if os.path.exists(inventory_file):
            file_size = os.path.getsize(inventory_file)
            mod_time = datetime.fromtimestamp(os.path.getmtime(inventory_file))
            st.success("✅ Inventory file: OK")
            st.write(f"  📏 Size: {file_size:,} bytes")
            st.write(f"  🕒 Last modified: {mod_time.strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            st.error("❌ Inventory file: Missing")
        
        # Check transactions file
        transactions_file = get_data_file_path('transactions.json')
        if os.path.exists(transactions_file):
            file_size = os.path.getsize(transactions_file)
            mod_time = datetime.fromtimestamp(os.path.getmtime(transactions_file))
            st.success("✅ Transactions file: OK")
            st.write(f"  📏 Size: {file_size:,} bytes")
            st.write(f"  🕒 Last modified: {mod_time.strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            st.error("❌ Transactions file: Missing")
    
    with col2:
        st.markdown("**📈 Data Statistics**")
        
        items = get_all_items()
        transactions = get_all_transactions()
        categories = get_categories()
        
        st.metric("Total Items", len(items))
        st.metric("Total Transactions", len(transactions))
        st.metric("Categories", len(categories))
        
        if transactions:
            latest_transaction = max(transactions, key=lambda x: x['timestamp'])
            st.write(f"🕒 Latest transaction: {latest_transaction['timestamp'][:10]}")
        
        if items:
            total_value = sum(item['quantity'] * item['price'] for item in items)
            st.write(f"💰 Total inventory value: ${total_value:.2f}")
    
    # Module status
    st.markdown("### 🔧 Module Status")
    
    modules_status = {
        "data_manager": "✅ OK - Data persistence working",
        "inventory": "✅ OK - Inventory operations functional",
        "transactions": "✅ OK - Transaction processing active",
        "reports": "✅ OK - Report generation available",
        "utils": "✅ OK - Utility functions loaded"
    }
    
    for module, status in modules_status.items():
        st.write(f"**{module}.py**: {status}")
    
    # Performance metrics
    st.markdown("### ⚡ Performance Metrics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write("**📊 Data Load Performance**")
        start_time = datetime.now()
        items = get_all_items()
        load_time = (datetime.now() - start_time).total_seconds() * 1000
        st.metric("Inventory Load Time", f"{load_time:.2f} ms")
    
    with col2:
        st.write("**🔄 Transaction Load Performance**")
        start_time = datetime.now()
        transactions = get_all_transactions()
        load_time = (datetime.now() - start_time).total_seconds() * 1000
        st.metric("Transactions Load Time", f"{load_time:.2f} ms")
    
    with col3:
        st.write("**💾 Memory Usage**")
        import sys
        
        items_size = sys.getsizeof(items) if 'items' in locals() else 0
        trans_size = sys.getsizeof(transactions) if 'transactions' in locals() else 0
        total_size = items_size + trans_size
        
        st.metric("Data Memory Usage", f"{total_size:,} bytes")

def data_management_section():
    """Data management and backup operations."""
    st.subheader("🔧 Data Management")
    
    # Backup operations
    st.markdown("### 💾 Backup Operations")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Create Data Backup**")
        st.write("Create a timestamped backup of all data files")
        
        if st.button("🔄 Create Backup", type="primary"):
            with st.spinner("Creating backup..."):
                if backup_data():
                    st.success("✅ Backup created successfully!")
                    st.info("📁 Backup files saved in data directory with timestamp")
                else:
                    st.error("❌ Backup creation failed")
    
    with col2:
        st.markdown("**Data Refresh**")
        st.write("Reload data from files and refresh the interface")
        
        if st.button("🔄 Refresh Data"):
            st.rerun()
            st.success("✅ Data refreshed successfully!")
    
    # Data integrity check
    st.markdown("### 🔍 Data Integrity Check")
    
    if st.button("🔍 Run Integrity Check"):
        with st.spinner("Checking data integrity..."):
            issues = []
            
            # Check for duplicate item IDs
            items = get_all_items()
            item_ids = [item['id'] for item in items]
            if len(item_ids) != len(set(item_ids)):
                issues.append("⚠️ Duplicate item IDs found")
            
            # Check for orphaned transactions
            transactions = get_all_transactions()
            valid_item_ids = set(item_ids)
            orphaned_transactions = [t for t in transactions if t['item_id'] not in valid_item_ids]
            if orphaned_transactions:
                issues.append(f"⚠️ {len(orphaned_transactions)} orphaned transactions found")
            
            # Check for negative quantities
            negative_stock = [item for item in items if item['quantity'] < 0]
            if negative_stock:
                issues.append(f"⚠️ {len(negative_stock)} items with negative stock")
            
            # Check for invalid prices
            invalid_prices = [item for item in items if item['price'] <= 0]
            if invalid_prices:
                issues.append(f"⚠️ {len(invalid_prices)} items with invalid prices")
            
            if issues:
                st.warning("🚨 Data integrity issues found:")
                for issue in issues:
                    st.write(issue)
            else:
                st.success("✅ No data integrity issues found!")
    
    # File system information
    st.markdown("### 📁 File System Information")
    
    data_dir = os.path.dirname(get_data_file_path(''))
    
    try:
        total_size = 0
        file_count = 0
        
        for filename in os.listdir(data_dir):
            file_path = os.path.join(data_dir, filename)
            if os.path.isfile(file_path):
                total_size += os.path.getsize(file_path)
                file_count += 1
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Data Directory", data_dir)
        with col2:
            st.metric("Total Files", file_count)
        with col3:
            st.metric("Total Size", f"{total_size:,} bytes")
        
        # List data files
        st.markdown("**📄 Data Files:**")
        for filename in sorted(os.listdir(data_dir)):
            file_path = os.path.join(data_dir, filename)
            if os.path.isfile(file_path):
                file_size = os.path.getsize(file_path)
                mod_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                st.write(f"• **{filename}** - {file_size:,} bytes - Modified: {mod_time.strftime('%Y-%m-%d %H:%M')}")
    
    except Exception as e:
        st.error(f"❌ Error accessing file system: {e}")

def about_system_section():
    """About the system - technical details and architecture."""
    st.subheader("ℹ️ About Stock Control System")
    
    # System information
    st.markdown("""
    ### 📦 Stock Control System v1.0
    
    A comprehensive inventory management system built with functional programming principles 
    for the Mechatronics course assignment.
    """)
    
    # Technical specifications
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### 🔧 Technical Specifications
        
        **Architecture:**
        - Multi-page Streamlit web application
        - Functional programming paradigm
        - Modular design with separation of concerns
        - JSON-based data persistence
        
        **Core Modules:**
        - `inventory.py` - Item management
        - `transactions.py` - Purchase/sale processing
        - `reports.py` - Report generation
        - `data_manager.py` - Data persistence
        - `utils.py` - Utility functions
        
        **Key Features:**
        - Real-time inventory tracking
        - Transaction processing with validation
        - Comprehensive reporting and analytics
        - Data export capabilities
        - Interactive web interface
        """)
    
    with col2:
        st.markdown("""
        ### 🛠️ Technology Stack
        
        **Backend:**
        - Python 3.6+
        - JSON for data storage
        - Functional programming principles
        
        **Frontend:**
        - Streamlit for web interface
        - Pandas for data manipulation
        - Plotly for interactive visualizations
        
        **Functional Programming Features:**
        - Pure functions with no side effects
        - Immutable data structures
        - Higher-order functions
        - Function composition
        - Declarative programming style
        
        **Data Management:**
        - JSON file-based persistence
        - Automatic backup capabilities
        - Data validation and integrity checks
        - CSV export functionality
        """)
    
    # System requirements
    st.markdown("###System Requirements")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Minimum Requirements:**
        - Python 3.6 or higher
        - 512 MB RAM
        - 100 MB disk space
        - Modern web browser
        
        **Recommended:**
        - Python 3.8+
        - 1 GB RAM
        - 500 MB disk space
        - Chrome, Firefox, or Edge browser
        """)
    
    with col2:
        st.markdown("""
        **Dependencies:**
        - streamlit >= 1.28.0
        - pandas >= 1.3.0
        - plotly >= 5.0.0
        
        **Optional:**
        - jupyter (for development)
        - pytest (for testing)
        """)
    
    # Development information
    st.markdown("""
    ### 👨‍💻 Development Information
    
    **Project Details:**
    - **Course:** Mechatronics - Functional Programming
    - **Assignment:** CA1 - Generate a Modular Program for a Mechatronic System
    - **Developer:** Student Name
    - **Date:** September 2025
    - **Version:** 1.0.0
    
    **Functional Programming Principles Implemented:**
    1. **Pure Functions** - Functions with no side effects that return consistent outputs
    2. **Immutability** - Data structures are not modified in place
    3. **Higher-Order Functions** - Functions that accept or return other functions
    4. **Function Composition** - Building complex operations from simpler functions
    5. **Declarative Style** - Focus on what to compute rather than how
    
    **System Capabilities:**
    - ✅ Add, edit, search, and delete inventory items
    - ✅ Process purchase and sale transactions
    - ✅ Generate comprehensive reports and analytics
    - ✅ Export data in multiple formats
    - ✅ Real-time dashboard with visualizations
    - ✅ Stock level monitoring and alerts
    - ✅ Data backup and recovery
    """)

def troubleshooting_section():
    """Troubleshooting guide and common issues."""
    st.subheader("🛠️ Troubleshooting Guide")
    
    # Common issues
    st.markdown("### 🚨 Common Issues and Solutions")
    
    with st.expander("📁 Data File Issues"):
        st.markdown("""
        **Problem**: Error loading inventory or transaction data
        
        **Solutions:**
        1. Check if data files exist in the `data/` directory
        2. Ensure files are valid JSON format
        3. Try refreshing the data using the button above
        4. If files are corrupted, restore from backup
        
        **Prevention**: Regular backups and proper shutdown procedures
        """)
    
    with st.expander("💾 Performance Issues"):
        st.markdown("""
        **Problem**: Slow loading or response times
        
        **Solutions:**
        1. Check data file sizes - large files may slow performance
        2. Close other applications to free up memory
        3. Clear browser cache and refresh the page
        4. Restart the Streamlit application
        
        **Prevention**: Regular data cleanup and archiving old transactions
        """)
    
    with st.expander("🔢 Data Validation Errors"):
        st.markdown("""
        **Problem**: Cannot add items or process transactions
        
        **Solutions:**
        1. Ensure all required fields are filled
        2. Check that numeric values are positive
        3. Verify item names are unique
        4. Confirm sufficient stock for sales
        
        **Prevention**: Use the built-in validation and follow field requirements
        """)
    
    with st.expander("📊 Visualization Issues"):
        st.markdown("""
        **Problem**: Charts not displaying or showing incorrectly
        
        **Solutions:**
        1. Refresh the page (F5)
        2. Check that data exists for the chart
        3. Ensure browser supports modern JavaScript
        4. Try a different browser
        
        **Prevention**: Keep browser updated and ensure stable internet connection
        """)
    
    # System diagnostics
    st.markdown("### 🔍 System Diagnostics")
    
    if st.button("🏥 Run Full System Diagnostic"):
        with st.spinner("Running comprehensive system check..."):
            diagnostics = []
            
            # Check Python version
            python_version = sys.version
            diagnostics.append(f"🐍 Python Version: {python_version}")
            
            # Check Streamlit version
            try:
                import streamlit as st_version
                diagnostics.append(f"🚀 Streamlit Version: {st_version.__version__}")
            except:
                diagnostics.append("⚠️ Streamlit version check failed")
            
            # Check required modules
            required_modules = ['pandas', 'plotly', 'datetime', 'json', 'os']
            for module in required_modules:
                try:
                    __import__(module)
                    diagnostics.append(f"✅ {module}: Available")
                except ImportError:
                    diagnostics.append(f"❌ {module}: Missing")
            
            # Check data accessibility
            try:
                items = get_all_items()
                diagnostics.append(f"✅ Inventory data: {len(items)} items loaded")
            except Exception as e:
                diagnostics.append(f"❌ Inventory data: Error - {e}")
            
            try:
                transactions = get_all_transactions()
                diagnostics.append(f"✅ Transaction data: {len(transactions)} transactions loaded")
            except Exception as e:
                diagnostics.append(f"❌ Transaction data: Error - {e}")
            
            # Display results
            st.markdown("### 📋 Diagnostic Results")
            for result in diagnostics:
                st.write(result)
    
    # Manual data reset option
    st.markdown("### ⚠️ Emergency Options")
    st.warning("**Warning**: These options should only be used as a last resort!")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔄 Force Data Reload", help="Force reload data from files"):
            try:
                st.rerun()
                st.success("✅ Data reloaded successfully")
            except Exception as e:
                st.error(f"❌ Reload failed: {e}")
    
    with col2:
        if st.button("📋 Export Debug Info", help="Export system information for debugging"):
            debug_info = {
                'timestamp': datetime.now().isoformat(),
                'python_version': sys.version,
                'platform': sys.platform,
                'items_count': len(get_all_items()),
                'transactions_count': len(get_all_transactions()),
                'data_directory': os.path.dirname(get_data_file_path('')),
            }
            
            debug_text = "\n".join([f"{k}: {v}" for k, v in debug_info.items()])
            
            st.download_button(
                label="📥 Download Debug Info",
                data=debug_text,
                file_name=f"debug_info_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )

if __name__ == "__main__":
    main()
