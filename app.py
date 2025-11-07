import streamlit as st
import pandas as pd
from datetime import datetime
import uuid
import os
from billing import BillingManager
from warehouse_manager import WarehouseManager
from whatsapp_sender import WhatsAppSender, validate_phone_input, format_phone_display

# Page configuration
st.set_page_config(
    page_title="Local Billing System",
    page_icon="🧾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize managers
@st.cache_resource
def get_billing_manager():
    return BillingManager()

@st.cache_resource
def get_warehouse_manager():
    return WarehouseManager()

@st.cache_resource  
def get_whatsapp_sender():
    return WhatsAppSender()

billing_manager = get_billing_manager()
warehouse_manager = get_warehouse_manager()
whatsapp_sender = get_whatsapp_sender()

# App header
st.title("🏪 Vijayalaxmi Furnishings - Billing System")
st.markdown("**Station Road, Gadag** | GSTIN: 29ABCDE1234F1Z5")
st.markdown("---")

# Main tabs
tab1, tab2 = st.tabs(["💳 Generate Invoice", "📊 Dashboard"])

with tab1:
    st.header("Create New Invoice")
    
    # Customer information
    st.subheader("Customer Information")
    col1, col2 = st.columns(2)
    with col1:
        customer_name = st.text_input("Customer Name*", placeholder="Enter customer name")
    with col2:
        customer_phone = st.text_input("Customer Phone*", placeholder="Enter 10-digit mobile number")
        
        # Phone validation feedback
        if customer_phone:
            is_valid, error_msg, formatted_phone = validate_phone_input(customer_phone)
            if is_valid:
                st.success(f"✅ Valid: {format_phone_display(formatted_phone)}")
            else:
                st.error(f"❌ {error_msg}")
    
    st.markdown("---")
    
    # Product information with dynamic rows
    st.subheader("Products")
    
    # Initialize session state for products
    if 'products' not in st.session_state:
        st.session_state.products = [{
            'product_category': 'Electronics',
            'product_name': '',
            'quantity': 1,
            'unit_price': 0.0,
            'discount_percent': 0.0
        }]
    
    # Initialize session state for generated invoice
    if 'generated_invoice' not in st.session_state:
        st.session_state.generated_invoice = None
    
    # Product categories
    product_categories = [
        "Electronics", "Food & Beverages", "Clothing & Fashion", 
        "Home & Garden", "Health & Beauty", "Sports & Fitness",
        "Books & Stationery", "Toys & Games", "Automotive",
        "Services", "Other"
    ]
    
    # Display products
    products_to_remove = []
    total_invoice_amount = 0.0
    
    for i, product in enumerate(st.session_state.products):
        with st.container():
            st.markdown(f"**Product {i+1}**")
            
            col1, col2, col3, col4 = st.columns([2, 2, 1, 1])
            
            with col1:
                product['product_category'] = st.selectbox(
                    f"Category*", 
                    product_categories,
                    index=product_categories.index(product['product_category']),
                    key=f"category_{i}"
                )
                product['product_name'] = st.text_input(
                    f"Product Name*", 
                    value=product['product_name'],
                    placeholder="Enter product name",
                    key=f"name_{i}"
                )
            
            with col2:
                product['quantity'] = st.number_input(
                    f"Quantity*", 
                    min_value=1, 
                    value=product['quantity'], 
                    step=1,
                    key=f"qty_{i}"
                )
                product['unit_price'] = st.number_input(
                    f"Unit Price (Rs.)*", 
                    min_value=0.0, 
                    value=product['unit_price'], 
                    step=0.01, 
                    format="%.2f",
                    key=f"price_{i}"
                )
            
            with col3:
                product['discount_percent'] = st.number_input(
                    f"Discount (%)", 
                    min_value=0.0, 
                    max_value=100.0, 
                    value=product['discount_percent'], 
                    step=0.1, 
                    format="%.1f",
                    key=f"discount_{i}"
                )
            
            with col4:
                st.markdown("<br>", unsafe_allow_html=True)  # Space for alignment
                if len(st.session_state.products) > 1:
                    if st.button(f"🗑️", key=f"remove_{i}", help="Remove this product"):
                        products_to_remove.append(i)
            
            # Calculate line total
            if product['unit_price'] > 0:
                subtotal = product['quantity'] * product['unit_price']
                discount_amount = subtotal * (product['discount_percent'] / 100)
                line_total = subtotal - discount_amount
                total_invoice_amount += line_total
                
                st.info(f"Line Total: Rs.{line_total:.2f} (Subtotal: Rs.{subtotal:.2f}, Discount: Rs.{discount_amount:.2f})")
            
            st.markdown("---")
    
    # Remove products (in reverse order to maintain indices)
    for i in reversed(products_to_remove):
        st.session_state.products.pop(i)
        st.rerun()
    
    # Add product button
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        if st.button("➕ Add Product", use_container_width=True):
            st.session_state.products.append({
                'product_category': 'Electronics',
                'product_name': '',
                'quantity': 1,
                'unit_price': 0.0,
                'discount_percent': 0.0
            })
            st.rerun()
    
    # Payment information
    st.subheader("Payment Information")
    payment_mode = st.selectbox("Payment Mode*", ["Cash", "UPI", "Card", "Credit"])
    
    # Invoice summary
    if total_invoice_amount > 0:
        st.markdown("---")
        st.subheader("Invoice Summary")
        col1, col2, col3 = st.columns(3)
        
        total_items = sum(p['quantity'] for p in st.session_state.products)
        total_discount = sum(
            (p['quantity'] * p['unit_price'] * p['discount_percent'] / 100) 
            for p in st.session_state.products
        )
        
        with col1:
            st.metric("Total Items", total_items)
        with col2:
            st.metric("Total Discount", f"Rs.{total_discount:.2f}")
        with col3:
            st.metric("**Total Amount**", f"Rs.{total_invoice_amount:.2f}")
    
    st.markdown("---")
    
    # Check if there's a generated invoice to display
    if st.session_state.generated_invoice:
        result = st.session_state.generated_invoice
        customer_name = result.get('customer_name', '')
        customer_phone = result.get('customer_phone', '')
        
        st.success(f"✅ Invoice generated successfully!")
        
        # Display invoice summary
        summary_text = f"""
        **Invoice ID:** {result['invoice_id']}  
        **Customer:** {result.get('customer_name', 'N/A')}  
        **Total Products:** {result.get('product_count', 'N/A')}  
        **Total Amount:** Rs.{result['total_amount']:.2f}  
        **CSV saved to:** {result['csv_file']}
        """
        
        if 'pdf_file' in result:
            summary_text += f"\n**PDF saved to:** {result['pdf_file']}"
            
            # PDF and WhatsApp buttons
            col1, col2, col3 = st.columns(3)
            
            with col1:
                # Add download button for PDF
                with open(result['pdf_file'], "rb") as pdf_file:
                    st.download_button(
                        label="📄 Download Invoice PDF",
                        data=pdf_file.read(),
                        file_name=f"{result['invoice_id']}.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                        key="download_pdf"
                    )
            
            with col2:
                # WhatsApp send button (only if phone is valid)
                if customer_phone:
                    is_phone_valid, _, formatted_phone = validate_phone_input(customer_phone)
                    if is_phone_valid:
                        if st.button("📱 Send via WhatsApp", use_container_width=True, type="secondary", key="send_whatsapp"):
                            # Prepare invoice data for WhatsApp
                            whatsapp_invoice_data = {
                                'customer_name': customer_name,
                                'invoice_id': result['invoice_id'],
                                'total_amount': result['total_amount']
                            }
                            
                            # Send WhatsApp message with PDF as image
                            with st.spinner("Converting PDF to image and opening WhatsApp..."):
                                success, message = whatsapp_sender.send_invoice_whatsapp(
                                    formatted_phone, 
                                    whatsapp_invoice_data,
                                    result['pdf_file']
                                )
                            
                            if success:
                                st.success(f"✅ {message}")
                                st.info("💡 WhatsApp Web will open with your invoice as an image. Please ensure you're logged in to WhatsApp Web.")
                                if "image sent" in message.lower():
                                    st.info("🖼️ Invoice PDF has been converted to a high-quality image for easy sharing!")
                            else:
                                st.error(f"❌ {message}")
                    else:
                        st.warning("📱 Fix phone number to enable WhatsApp sending")
                else:
                    st.info("📱 Enter customer phone to enable WhatsApp")
            
            with col3:
                # Clear invoice and create new one
                if st.button("🆕 Create New Invoice", use_container_width=True, key="new_invoice"):
                    st.session_state.generated_invoice = None
                    # Reset products to single empty product
                    st.session_state.products = [{
                        'product_category': 'Electronics',
                        'product_name': '',
                        'quantity': 1,
                        'unit_price': 0.0,
                        'discount_percent': 0.0
                    }]
                    st.rerun()
        elif 'pdf_error' in result:
            summary_text += f"\n⚠️ **PDF Warning:** {result['pdf_error']}"
        
        st.info(summary_text)
        st.markdown("---")
    
    # Generate invoice button (only show if no invoice generated)
    if not st.session_state.generated_invoice:
        if st.button("🧾 Generate Invoice", type="primary", use_container_width=True):
            # Validation
            missing_fields = []
            if not customer_name.strip():
                missing_fields.append("Customer Name")
            if not customer_phone.strip():
                missing_fields.append("Customer Phone")
            
            # Validate products
            valid_products = []
            for i, product in enumerate(st.session_state.products):
                if not product['product_name'].strip():
                    missing_fields.append(f"Product {i+1} Name")
                elif product['unit_price'] <= 0:
                    missing_fields.append(f"Product {i+1} Unit Price")
                else:
                    valid_products.append(product)
            
            if missing_fields:
                st.error(f"Please fill in the following required fields: {', '.join(missing_fields)}")
            elif not valid_products:
                st.error("Please add at least one valid product")
            else:
                try:
                    # Prepare invoice data
                    invoice_data = {
                        'customer_name': customer_name.strip(),
                        'customer_phone': customer_phone.strip(),
                        'products': valid_products,
                        'payment_mode': payment_mode,
                        'total_amount': total_invoice_amount
                    }
                    
                    result = billing_manager.create_multi_product_invoice(invoice_data)
                    
                    if result['success']:
                        # Store the result in session state with additional info
                        result['customer_name'] = customer_name.strip()
                        result['customer_phone'] = customer_phone.strip()
                        result['product_count'] = len(valid_products)
                        st.session_state.generated_invoice = result
                        st.rerun()
                    else:
                        st.error(f"Error generating invoice: {result.get('error', 'Unknown error')}")
                        
                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")

with tab2:
    st.header("📊 Sales Dashboard")
    
    # Refresh data button
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("🔄 Refresh Data"):
            # Clear all cached resources
            st.cache_resource.clear()
            # Force reload of warehouse data
            try:
                warehouse_manager.load_csv_to_duckdb()
                st.success("Data refreshed successfully!")
            except Exception as e:
                st.error(f"Error refreshing data: {e}")
            st.rerun()
    
    try:
        # Load warehouse data
        warehouse_manager.load_csv_to_duckdb()
        
        # Get summary data
        summary = warehouse_manager.get_sales_summary()
        
        if summary:
            # Metrics row
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Sales", f"Rs.{summary.get('total_sales', 0):.2f}")
            with col2:
                st.metric("Total Bills", summary.get('total_bills', 0))
            with col3:
                st.metric("Average Bill", f"Rs.{summary.get('average_bill', 0):.2f}")
            with col4:
                st.metric("Today's Sales", f"Rs.{summary.get('today_sales', 0):.2f}")
            
            st.markdown("---")
            
            # Charts and tables
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Sales by Payment Mode")
                payment_data = warehouse_manager.get_sales_by_payment_mode()
                if payment_data:
                    df_payment = pd.DataFrame(payment_data)
                    st.bar_chart(df_payment.set_index('payment_mode')['total_amount'])
                else:
                    st.info("No payment data available")
            
            with col2:
                st.subheader("Top Products")
                top_products = warehouse_manager.get_top_products(limit=5)
                if top_products:
                    df_products = pd.DataFrame(top_products)
                    st.dataframe(df_products, use_container_width=True)
                else:
                    st.info("No product data available")
            
            # Recent transactions
            st.subheader("Recent Transactions")
            recent_transactions = warehouse_manager.get_recent_transactions(limit=10)
            if recent_transactions:
                df_recent = pd.DataFrame(recent_transactions)
                st.dataframe(df_recent, use_container_width=True)
            else:
                st.info("No recent transactions found")
                
        else:
            st.info("No sales data available. Generate some invoices to see dashboard data!")
            
    except Exception as e:
        st.error(f"Error loading dashboard data: {str(e)}")
        st.info("Make sure to generate some invoices first!")

# Sidebar with system info
st.sidebar.title("🏪 Vijayalaxmi Furnishings")
st.sidebar.markdown("**Station Road, Gadag**")
st.sidebar.markdown("GSTIN: 29ABCDE1234F1Z5")
st.sidebar.markdown("---")
st.sidebar.info(f"""
**Date:** {datetime.now().strftime('%Y-%m-%d')}  
**Time:** {datetime.now().strftime('%H:%M:%S')}
""")

# Data folders info
st.sidebar.subheader("Data Storage")
data_files = len([f for f in os.listdir('data') if f.endswith('.csv')]) if os.path.exists('data') else 0
invoice_files = len([f for f in os.listdir('invoices') if f.endswith('.pdf')]) if os.path.exists('invoices') else 0

st.sidebar.metric("CSV Files", data_files)
st.sidebar.metric("Invoice PDFs", invoice_files)

# Footer
st.markdown("---")
st.markdown("*Vijayalaxmi Furnishings - Station Road, Gadag - All data stored locally*")