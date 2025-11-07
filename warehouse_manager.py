import duckdb
import pandas as pd
import os
from datetime import datetime
from billing import BillingManager

class WarehouseManager:
    def __init__(self, db_path="duckdb_warehouse/sales_warehouse.db", data_dir="data"):
        self.db_path = db_path
        self.data_dir = data_dir
        self.billing_manager = BillingManager(data_dir)
        self.ensure_warehouse_directory()
        self.create_tables()
    
    def ensure_warehouse_directory(self):
        """Create warehouse directory if it doesn't exist"""
        warehouse_dir = os.path.dirname(self.db_path)
        if not os.path.exists(warehouse_dir):
            os.makedirs(warehouse_dir)
    
    def get_connection(self):
        """Get DuckDB connection"""
        return duckdb.connect(self.db_path)
    
    def create_tables(self):
        """Create the sales_transactions table if it doesn't exist"""
        try:
            conn = self.get_connection()
            
            create_table_sql = """
            CREATE TABLE IF NOT EXISTS sales_transactions (
                invoice_id TEXT,
                invoice_date DATE,
                customer_name TEXT,
                customer_phone TEXT,
                product_category TEXT,
                product_name TEXT,
                quantity INTEGER,
                unit_price DOUBLE,
                discount_percent DOUBLE,
                discount_amount DOUBLE,
                line_total DOUBLE,
                invoice_total DOUBLE,
                payment_mode TEXT,
                created_at TIMESTAMP,
                PRIMARY KEY (invoice_id, product_name)
            )
            """
            
            conn.execute(create_table_sql)
            conn.close()
            
        except Exception as e:
            print(f"Error creating tables: {e}")
    
    def load_csv_to_duckdb(self):
        """Load all CSV files from data directory into DuckDB"""
        try:
            conn = self.get_connection()
            
            # Get all CSV files
            csv_files = self.billing_manager.get_all_csv_files()
            
            if not csv_files:
                conn.close()
                return True
            
            # Process each CSV file
            for csv_file in csv_files:
                try:
                    # Read CSV file with error handling
                    df = pd.read_csv(csv_file, on_bad_lines='skip')
                    
                    if df.empty:
                        continue
                    
                    print(f"Processing {csv_file} with {len(df)} records")
                    
                    # Handle both old and new CSV formats
                    for _, row in df.iterrows():
                        try:
                            # Skip rows with missing essential data
                            if pd.isna(row.get('invoice_id')) or pd.isna(row.get('customer_name')):
                                continue
                                
                            # Check if it's old format or new format
                            if 'line_total' in df.columns and 'invoice_total' in df.columns:
                                # New multi-product format
                                discount_percent = float(row.get('discount_percent', 0))
                                discount_amount = float(row.get('discount_amount', 0))
                                line_total = float(row.get('line_total', 0))
                                invoice_total = float(row.get('invoice_total', 0))
                            elif 'discount_percent' in df.columns:
                                # New single-product format
                                discount_percent = float(row.get('discount_percent', 0))
                                discount_amount = float(row.get('discount_amount', 0))
                                line_total = float(row.get('total_amount', 0))
                                invoice_total = float(row.get('total_amount', 0))
                            else:
                                # Old format - convert fixed discount to percentage
                                old_discount = float(row.get('discount', 0))
                                subtotal = float(row['quantity']) * float(row['unit_price'])
                                if subtotal > 0:
                                    discount_percent = (old_discount / subtotal) * 100
                                    discount_amount = old_discount
                                else:
                                    discount_percent = 0
                                    discount_amount = 0
                                line_total = float(row.get('total_amount', 0))
                                invoice_total = float(row.get('total_amount', 0))
                            
                            insert_sql = """
                            INSERT OR REPLACE INTO sales_transactions 
                            (invoice_id, invoice_date, customer_name, customer_phone,
                             product_category, product_name, quantity, unit_price,
                             discount_percent, discount_amount, line_total, invoice_total, 
                             payment_mode, created_at)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """
                            
                            conn.execute(insert_sql, (
                                row['invoice_id'],
                                row['invoice_date'],
                                row['customer_name'],
                                row['customer_phone'],
                                row['product_category'],
                                row['product_name'],
                                row['quantity'],
                                row['unit_price'],
                                discount_percent,
                                discount_amount,
                                line_total,
                                invoice_total,
                                row['payment_mode'],
                                row['created_at']
                            ))
                        except Exception as row_error:
                            print(f"Error processing row in {csv_file}: {row_error}")
                            continue
                    
                except Exception as e:
                    print(f"Error processing file {csv_file}: {e}")
                    continue
            
            conn.close()
            return True
            
        except Exception as e:
            print(f"Error loading CSV to DuckDB: {e}")
            return False
    
    def get_sales_summary(self):
        """Get overall sales summary"""
        try:
            conn = self.get_connection()
            
            # Overall summary - use DISTINCT to avoid double counting multi-product invoices
            summary_sql = """
            SELECT 
                COUNT(DISTINCT invoice_id) as total_bills,
                COALESCE(SUM(DISTINCT invoice_total), 0) as total_sales,
                COALESCE(AVG(DISTINCT invoice_total), 0) as average_bill
            FROM sales_transactions
            """
            
            result = conn.execute(summary_sql).fetchone()
            
            # Today's summary
            today = datetime.now().strftime('%Y-%m-%d')
            today_sql = """
            SELECT COALESCE(SUM(DISTINCT invoice_total), 0) as today_sales
            FROM sales_transactions 
            WHERE invoice_date = ?
            """
            
            today_result = conn.execute(today_sql, (today,)).fetchone()
            
            conn.close()
            
            return {
                'total_bills': result[0] if result else 0,
                'total_sales': result[1] if result else 0,
                'average_bill': result[2] if result else 0,
                'today_sales': today_result[0] if today_result else 0
            }
            
        except Exception as e:
            print(f"Error getting sales summary: {e}")
            return None
    
    def get_sales_by_payment_mode(self):
        """Get sales breakdown by payment mode"""
        try:
            conn = self.get_connection()
            
            sql = """
            SELECT 
                payment_mode,
                COUNT(DISTINCT invoice_id) as transaction_count,
                SUM(DISTINCT invoice_total) as total_amount
            FROM sales_transactions 
            GROUP BY payment_mode
            ORDER BY total_amount DESC
            """
            
            results = conn.execute(sql).fetchall()
            conn.close()
            
            return [
                {
                    'payment_mode': row[0],
                    'transaction_count': row[1],
                    'total_amount': row[2]
                }
                for row in results
            ]
            
        except Exception as e:
            print(f"Error getting payment mode data: {e}")
            return []
    
    def get_top_products(self, limit=5):
        """Get top-selling products"""
        try:
            conn = self.get_connection()
            
            sql = """
            SELECT 
                product_name,
                product_category,
                SUM(quantity) as total_quantity,
                COUNT(*) as times_sold,
                SUM(line_total) as total_revenue
            FROM sales_transactions 
            GROUP BY product_name, product_category
            ORDER BY total_revenue DESC
            LIMIT ?
            """
            
            results = conn.execute(sql, (limit,)).fetchall()
            conn.close()
            
            return [
                {
                    'product_name': row[0],
                    'product_category': row[1],
                    'total_quantity': row[2],
                    'times_sold': row[3],
                    'total_revenue': row[4]
                }
                for row in results
            ]
            
        except Exception as e:
            print(f"Error getting top products: {e}")
            return []
    
    def get_recent_transactions(self, limit=10):
        """Get recent transactions"""
        try:
            conn = self.get_connection()
            
            sql = """
            SELECT 
                invoice_id,
                invoice_date,
                customer_name,
                product_name,
                quantity,
                line_total,
                payment_mode
            FROM sales_transactions 
            ORDER BY created_at DESC
            LIMIT ?
            """
            
            results = conn.execute(sql, (limit,)).fetchall()
            conn.close()
            
            return [
                {
                    'invoice_id': row[0],
                    'invoice_date': row[1],
                    'customer_name': row[2],
                    'product_name': row[3],
                    'quantity': row[4],
                    'total_amount': row[5],
                    'payment_mode': row[6]
                }
                for row in results
            ]
            
        except Exception as e:
            print(f"Error getting recent transactions: {e}")
            return []
    
    def get_daily_sales_trend(self, days=7):
        """Get daily sales trend for the last N days"""
        try:
            conn = self.get_connection()
            
            sql = """
            SELECT 
                invoice_date,
                COUNT(*) as transaction_count,
                SUM(total_amount) as daily_sales
            FROM sales_transactions 
            WHERE invoice_date >= date('now', '-{} days')
            GROUP BY invoice_date
            ORDER BY invoice_date DESC
            """.format(days)
            
            results = conn.execute(sql).fetchall()
            conn.close()
            
            return [
                {
                    'date': row[0],
                    'transaction_count': row[1],
                    'daily_sales': row[2]
                }
                for row in results
            ]
            
        except Exception as e:
            print(f"Error getting daily sales trend: {e}")
            return []
    
    def get_customer_analysis(self, limit=10):
        """Get customer purchase analysis"""
        try:
            conn = self.get_connection()
            
            sql = """
            SELECT 
                customer_name,
                customer_phone,
                COUNT(*) as total_orders,
                SUM(total_amount) as total_spent,
                AVG(total_amount) as avg_order_value,
                MAX(invoice_date) as last_purchase
            FROM sales_transactions 
            GROUP BY customer_name, customer_phone
            ORDER BY total_spent DESC
            LIMIT ?
            """
            
            results = conn.execute(sql, (limit,)).fetchall()
            conn.close()
            
            return [
                {
                    'customer_name': row[0],
                    'customer_phone': row[1],
                    'total_orders': row[2],
                    'total_spent': row[3],
                    'avg_order_value': row[4],
                    'last_purchase': row[5]
                }
                for row in results
            ]
            
        except Exception as e:
            print(f"Error getting customer analysis: {e}")
            return []
    
    def cleanup_database(self):
        """Clean up and optimize database"""
        try:
            conn = self.get_connection()
            conn.execute("VACUUM")
            conn.close()
            return True
            
        except Exception as e:
            print(f"Error cleaning up database: {e}")
            return False