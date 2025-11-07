import pandas as pd
import os
from datetime import datetime
import uuid
import json
from pdf_generator_professional import InvoicePDFGenerator

class BillingManager:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.pdf_generator = InvoicePDFGenerator()
        self.ensure_data_directory()
    
    def ensure_data_directory(self):
        """Create data directory if it doesn't exist"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def generate_invoice_id(self, date_str):
        """Generate unique invoice ID in format INV-YYYYMMDD-XXX"""
        csv_file = self.get_daily_csv_path(date_str)
        
        # Count existing invoices for today
        if os.path.exists(csv_file):
            try:
                df = pd.read_csv(csv_file)
                today_count = len(df)
            except:
                today_count = 0
        else:
            today_count = 0
        
        # Generate new invoice ID
        invoice_number = str(today_count + 1).zfill(3)
        invoice_id = f"INV-{date_str.replace('-', '')}-{invoice_number}"
        
        return invoice_id
    
    def get_daily_csv_path(self, date_str=None):
        """Get the path for today's CSV file"""
        if date_str is None:
            date_str = datetime.now().strftime('%Y-%m-%d')
        
        return os.path.join(self.data_dir, f"{date_str}.csv")
    
    def calculate_total(self, quantity, unit_price, discount_percent=0):
        """Calculate total amount with percentage discount"""
        subtotal = quantity * unit_price
        discount_amount = subtotal * (discount_percent / 100)
        total = max(0, subtotal - discount_amount)
        return subtotal, discount_amount, total
    
    def create_invoice(self, invoice_data):
        """Create a new invoice and save to CSV"""
        try:
            # Get current timestamp
            now = datetime.now()
            date_str = now.strftime('%Y-%m-%d')
            timestamp = now.strftime('%Y-%m-%d %H:%M:%S')
            
            # Generate invoice ID
            invoice_id = self.generate_invoice_id(date_str)
            
            # Calculate totals
            subtotal, discount_amount, total_amount = self.calculate_total(
                invoice_data['quantity'],
                invoice_data['unit_price'],
                invoice_data.get('discount_percent', 0)
            )
            
            # Prepare the record
            record = {
                'invoice_id': invoice_id,
                'invoice_date': date_str,
                'customer_name': invoice_data['customer_name'],
                'customer_phone': invoice_data['customer_phone'],
                'product_category': invoice_data['product_category'],
                'product_name': invoice_data['product_name'],
                'quantity': invoice_data['quantity'],
                'unit_price': invoice_data['unit_price'],
                'discount_percent': invoice_data.get('discount_percent', 0),
                'discount_amount': discount_amount,
                'total_amount': total_amount,
                'payment_mode': invoice_data['payment_mode'],
                'created_at': timestamp
            }
            
            # Save to CSV
            csv_file = self.get_daily_csv_path(date_str)
            csv_success = self.save_to_csv(record, csv_file)
            
            # Generate PDF
            pdf_data = record.copy()
            pdf_result = self.pdf_generator.generate_invoice_pdf(pdf_data)
            
            if csv_success and pdf_result['success']:
                return {
                    'success': True,
                    'invoice_id': invoice_id,
                    'total_amount': total_amount,
                    'csv_file': csv_file,
                    'pdf_file': pdf_result['pdf_path'],
                    'record': record
                }
            elif csv_success:
                return {
                    'success': True,
                    'invoice_id': invoice_id,
                    'total_amount': total_amount,
                    'csv_file': csv_file,
                    'pdf_error': pdf_result.get('error', 'PDF generation failed'),
                    'record': record
                }
            else:
                return {
                    'success': False,
                    'error': 'Failed to save to CSV'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_multi_product_invoice(self, invoice_data):
        """Create a new invoice with multiple products and save to CSV"""
        try:
            # Get current timestamp
            now = datetime.now()
            date_str = now.strftime('%Y-%m-%d')
            timestamp = now.strftime('%Y-%m-%d %H:%M:%S')
            
            # Generate invoice ID
            invoice_id = self.generate_invoice_id(date_str)
            
            # Prepare records for each product
            records = []
            total_invoice_amount = 0.0
            
            for product in invoice_data['products']:
                # Calculate totals for this product
                subtotal, discount_amount, total_amount = self.calculate_total(
                    product['quantity'],
                    product['unit_price'],
                    product.get('discount_percent', 0)
                )
                
                total_invoice_amount += total_amount
                
                # Prepare the record for this product line
                record = {
                    'invoice_id': invoice_id,
                    'invoice_date': date_str,
                    'customer_name': invoice_data['customer_name'],
                    'customer_phone': invoice_data['customer_phone'],
                    'product_category': product['product_category'],
                    'product_name': product['product_name'],
                    'quantity': product['quantity'],
                    'unit_price': product['unit_price'],
                    'discount_percent': product.get('discount_percent', 0),
                    'discount_amount': discount_amount,
                    'line_total': total_amount,
                    'invoice_total': total_invoice_amount,  # Will be updated after all products
                    'payment_mode': invoice_data['payment_mode'],
                    'created_at': timestamp
                }
                
                records.append(record)
            
            # Update all records with final invoice total
            for record in records:
                record['invoice_total'] = total_invoice_amount
            
            # Save all records to CSV
            csv_file = self.get_daily_csv_path(date_str)
            csv_success = True
            
            for record in records:
                if not self.save_to_csv(record, csv_file):
                    csv_success = False
                    break
            
            # Generate PDF with all products
            if csv_success:
                pdf_data = {
                    'invoice_id': invoice_id,
                    'invoice_date': date_str,
                    'customer_name': invoice_data['customer_name'],
                    'customer_phone': invoice_data['customer_phone'],
                    'products': invoice_data['products'],
                    'total_amount': total_invoice_amount,
                    'payment_mode': invoice_data['payment_mode'],
                    'created_at': timestamp
                }
                
                pdf_result = self.pdf_generator.generate_multi_product_invoice_pdf(pdf_data)
                
                if pdf_result['success']:
                    return {
                        'success': True,
                        'invoice_id': invoice_id,
                        'total_amount': total_invoice_amount,
                        'csv_file': csv_file,
                        'pdf_file': pdf_result['pdf_path'],
                        'records': records
                    }
                else:
                    return {
                        'success': True,
                        'invoice_id': invoice_id,
                        'total_amount': total_invoice_amount,
                        'csv_file': csv_file,
                        'pdf_error': pdf_result.get('error', 'PDF generation failed'),
                        'records': records
                    }
            else:
                return {
                    'success': False,
                    'error': 'Failed to save to CSV'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def save_to_csv(self, record, csv_file):
        """Save a record to CSV file"""
        try:
            # Define column order
            columns = [
                'invoice_id', 'invoice_date', 'customer_name', 'customer_phone',
                'product_category', 'product_name', 'quantity', 'unit_price',
                'discount_percent', 'discount_amount', 'line_total', 'invoice_total', 
                'payment_mode', 'created_at'
            ]
            
            # Create DataFrame from record
            df_new = pd.DataFrame([record])
            
            # Check if file exists
            if os.path.exists(csv_file):
                # Append to existing file
                df_new.to_csv(csv_file, mode='a', header=False, index=False, columns=columns)
            else:
                # Create new file with headers
                df_new.to_csv(csv_file, index=False, columns=columns)
            
            return True
            
        except Exception as e:
            print(f"Error saving to CSV: {e}")
            return False
    
    def get_daily_sales_summary(self, date_str=None):
        """Get summary of sales for a specific day"""
        if date_str is None:
            date_str = datetime.now().strftime('%Y-%m-%d')
        
        csv_file = self.get_daily_csv_path(date_str)
        
        if not os.path.exists(csv_file):
            return {
                'date': date_str,
                'total_sales': 0,
                'total_bills': 0,
                'average_bill': 0,
                'transactions': []
            }
        
        try:
            df = pd.read_csv(csv_file)
            
            return {
                'date': date_str,
                'total_sales': df['total_amount'].sum(),
                'total_bills': len(df),
                'average_bill': df['total_amount'].mean(),
                'transactions': df.to_dict('records')
            }
            
        except Exception as e:
            print(f"Error reading daily summary: {e}")
            return {
                'date': date_str,
                'total_sales': 0,
                'total_bills': 0,
                'average_bill': 0,
                'transactions': []
            }
    
    def get_all_csv_files(self):
        """Get list of all CSV files in data directory"""
        if not os.path.exists(self.data_dir):
            return []
        
        csv_files = []
        for filename in os.listdir(self.data_dir):
            if filename.endswith('.csv'):
                full_path = os.path.join(self.data_dir, filename)
                csv_files.append(full_path)
        
        return sorted(csv_files)
    
    def validate_invoice_data(self, invoice_data):
        """Validate invoice data before processing"""
        required_fields = [
            'customer_name', 'customer_phone', 'product_category',
            'product_name', 'quantity', 'unit_price', 'payment_mode'
        ]
        
        errors = []
        
        # Check required fields
        for field in required_fields:
            if field not in invoice_data or not str(invoice_data[field]).strip():
                errors.append(f"{field.replace('_', ' ').title()} is required")
        
        # Validate numeric fields
        if 'quantity' in invoice_data:
            try:
                quantity = float(invoice_data['quantity'])
                if quantity <= 0:
                    errors.append("Quantity must be greater than 0")
            except (ValueError, TypeError):
                errors.append("Quantity must be a valid number")
        
        if 'unit_price' in invoice_data:
            try:
                price = float(invoice_data['unit_price'])
                if price <= 0:
                    errors.append("Unit price must be greater than 0")
            except (ValueError, TypeError):
                errors.append("Unit price must be a valid number")
        
        if 'discount_percent' in invoice_data and invoice_data['discount_percent']:
            try:
                discount = float(invoice_data['discount_percent'])
                if discount < 0 or discount > 100:
                    errors.append("Discount percentage must be between 0 and 100")
            except (ValueError, TypeError):
                errors.append("Discount percentage must be a valid number")
        
        return errors