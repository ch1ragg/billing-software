#!/usr/bin/env python3
"""
DuckDB Query Helper and System Debugger
This script helps you query your DuckDB database and debug issues.
"""

import duckdb
import pandas as pd
import os
from warehouse_manager import WarehouseManager
from billing import BillingManager

def query_duckdb():
    """Interactive DuckDB query helper"""
    print("🦆 DuckDB Query Helper")
    print("=" * 50)
    
    # Initialize warehouse manager
    wm = WarehouseManager()
    
    # Load latest data
    print("📥 Loading CSV data into DuckDB...")
    success = wm.load_csv_to_duckdb()
    
    if success:
        print("✅ Data loaded successfully!")
    else:
        print("❌ Error loading data")
        return
    
    # Show available tables
    conn = wm.get_connection()
    tables = conn.execute("SHOW TABLES").fetchall()
    print(f"\n📋 Available tables: {[table[0] for table in tables]}")
    
    # Show table schema
    if tables:
        schema = conn.execute("DESCRIBE sales_transactions").fetchall()
        print(f"\n🏗️  Table schema:")
        for col in schema:
            print(f"   {col[0]} ({col[1]})")
    
    # Sample queries
    print(f"\n📊 Sample Queries:")
    sample_queries = [
        "SELECT COUNT(*) as total_transactions FROM sales_transactions",
        "SELECT SUM(total_amount) as total_revenue FROM sales_transactions",
        "SELECT payment_mode, COUNT(*) as count FROM sales_transactions GROUP BY payment_mode",
        "SELECT product_category, SUM(total_amount) as revenue FROM sales_transactions GROUP BY product_category ORDER BY revenue DESC",
        "SELECT * FROM sales_transactions ORDER BY created_at DESC LIMIT 5"
    ]
    
    for i, query in enumerate(sample_queries, 1):
        print(f"\n{i}. {query}")
        try:
            result = conn.execute(query).fetchall()
            if result:
                print(f"   Result: {result}")
            else:
                print("   No results")
        except Exception as e:
            print(f"   Error: {e}")
    
    conn.close()

def debug_system():
    """Debug the billing system"""
    print("\n🔍 System Debug Information")
    print("=" * 50)
    
    # Check directories
    directories = ['data', 'invoices', 'duckdb_warehouse']
    for dir_name in directories:
        if os.path.exists(dir_name):
            files = os.listdir(dir_name)
            print(f"📁 {dir_name}/: {len(files)} files")
            for file in files[:5]:  # Show first 5 files
                print(f"   - {file}")
            if len(files) > 5:
                print(f"   ... and {len(files) - 5} more files")
        else:
            print(f"❌ {dir_name}/ directory not found")
    
    # Check CSV format
    print(f"\n📄 CSV Format Check:")
    bm = BillingManager()
    csv_files = bm.get_all_csv_files()
    
    if csv_files:
        latest_csv = csv_files[-1]
        print(f"📋 Latest CSV: {latest_csv}")
        
        try:
            df = pd.read_csv(latest_csv)
            print(f"📊 Columns: {list(df.columns)}")
            print(f"📈 Rows: {len(df)}")
            
            if len(df) > 0:
                print(f"🔍 Sample data:")
                print(df.iloc[0].to_dict())
                
        except Exception as e:
            print(f"❌ Error reading CSV: {e}")
    else:
        print("❌ No CSV files found")
    
    # Test PDF generation
    print(f"\n🗂️  PDF Generation Test:")
    try:
        from pdf_generator import InvoicePDFGenerator
        
        pdf_gen = InvoicePDFGenerator()
        print("✅ PDF generator imported successfully")
        
        # Test with sample data
        test_data = {
            'invoice_id': 'TEST-001',
            'invoice_date': '2025-11-06',
            'customer_name': 'Test Customer',
            'customer_phone': '1234567890',
            'product_category': 'Test Category',
            'product_name': 'Test Product',
            'quantity': 1,
            'unit_price': 100.0,
            'discount_percent': 10.0,
            'total_amount': 90.0,
            'payment_mode': 'Cash'
        }
        
        result = pdf_gen.generate_invoice_pdf(test_data)
        if result['success']:
            print(f"✅ Test PDF generated: {result['pdf_path']}")
        else:
            print(f"❌ PDF generation failed: {result['error']}")
            
    except Exception as e:
        print(f"❌ PDF generator error: {e}")
        import traceback
        traceback.print_exc()

def custom_query():
    """Allow custom SQL queries"""
    print(f"\n💻 Custom Query Mode")
    print("=" * 50)
    print("Enter SQL queries (type 'exit' to quit):")
    
    wm = WarehouseManager()
    conn = wm.get_connection()
    
    while True:
        try:
            query = input("\nSQL> ").strip()
            
            if query.lower() in ['exit', 'quit', 'q']:
                break
                
            if not query:
                continue
                
            # Execute query
            result = conn.execute(query).fetchall()
            
            if result:
                # Get column names
                columns = [desc[0] for desc in conn.description]
                df = pd.DataFrame(result, columns=columns)
                print(df.to_string(index=False))
            else:
                print("Query executed successfully (no results)")
                
        except Exception as e:
            print(f"Error: {e}")
    
    conn.close()

if __name__ == "__main__":
    print("🦆 DuckDB Billing System Helper")
    print("=" * 50)
    
    while True:
        print(f"\nChoose an option:")
        print("1. Run sample queries")
        print("2. Debug system")
        print("3. Custom SQL queries")
        print("4. Exit")
        
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == '1':
            query_duckdb()
        elif choice == '2':
            debug_system()
        elif choice == '3':
            custom_query()
        elif choice == '4':
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please try again.")