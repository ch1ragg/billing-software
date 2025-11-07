#!/usr/bin/env python3
"""
Simple DuckDB Query Helper
Run this script to query your billing database easily.
"""

import duckdb
import pandas as pd
from warehouse_manager import WarehouseManager

def main():
    print("🦆 DuckDB Billing Database Query Helper")
    print("=" * 50)
    
    # Initialize and load data
    wm = WarehouseManager()
    print("📥 Loading latest CSV data...")
    wm.load_csv_to_duckdb()
    
    conn = wm.get_connection()
    
    # Show available data
    count = conn.execute("SELECT COUNT(*) FROM sales_transactions").fetchone()[0]
    print(f"📊 Total records in database: {count}")
    
    if count == 0:
        print("❌ No data found. Generate some invoices first!")
        return
    
    print(f"\n🔍 Quick Queries:")
    
    # 1. Total sales
    total_sales = conn.execute("SELECT SUM(total_amount) FROM sales_transactions").fetchone()[0]
    print(f"💰 Total Sales: Rs.{total_sales:.2f}")
    
    # 2. Sales by payment mode
    print(f"\n💳 Sales by Payment Mode:")
    payment_results = conn.execute("""
        SELECT payment_mode, COUNT(*) as transactions, SUM(total_amount) as total
        FROM sales_transactions 
        GROUP BY payment_mode
        ORDER BY total DESC
    """).fetchall()
    
    for row in payment_results:
        print(f"   {row[0]}: {row[1]} transactions, Rs.{row[2]:.2f}")
    
    # 3. Top products
    print(f"\n🏆 Top Products:")
    product_results = conn.execute("""
        SELECT product_name, SUM(quantity) as total_qty, SUM(total_amount) as revenue
        FROM sales_transactions 
        GROUP BY product_name
        ORDER BY revenue DESC
        LIMIT 5
    """).fetchall()
    
    for i, row in enumerate(product_results, 1):
        print(f"   {i}. {row[0]}: {row[1]} units, Rs.{row[2]:.2f}")
    
    # 4. Recent transactions
    print(f"\n📋 Recent Transactions:")
    recent_results = conn.execute("""
        SELECT invoice_id, customer_name, product_name, total_amount, payment_mode
        FROM sales_transactions 
        ORDER BY created_at DESC
        LIMIT 5
    """).fetchall()
    
    for row in recent_results:
        print(f"   {row[0]} | {row[1]} | {row[2]} | Rs.{row[3]:.2f} | {row[4]}")
    
    # Interactive mode
    print(f"\n💻 Custom Query Mode (type 'exit' to quit):")
    print("Sample queries:")
    print("  SELECT * FROM sales_transactions WHERE customer_name LIKE '%John%'")
    print("  SELECT invoice_date, SUM(total_amount) FROM sales_transactions GROUP BY invoice_date")
    print("  SELECT AVG(total_amount) FROM sales_transactions")
    
    while True:
        try:
            query = input("\nSQL> ").strip()
            
            if query.lower() in ['exit', 'quit', 'q']:
                break
            
            if not query:
                continue
            
            result = conn.execute(query).fetchall()
            
            if result:
                # Get column names
                columns = [desc[0] for desc in conn.description]
                df = pd.DataFrame(result, columns=columns)
                print(df.to_string(index=False))
            else:
                print("Query executed (no results)")
                
        except Exception as e:
            print(f"❌ Error: {e}")
    
    conn.close()
    print("👋 Goodbye!")

if __name__ == "__main__":
    main()