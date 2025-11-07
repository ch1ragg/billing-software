from fpdf import FPDF
import os
from datetime import datetime

class InvoicePDFGenerator:
    def __init__(self, invoices_dir="invoices"):
        self.invoices_dir = str(invoices_dir)  # Ensure it's a string
        self.ensure_invoices_directory()
    
    def ensure_invoices_directory(self):
        """Create invoices directory if it doesn't exist"""
        if not os.path.exists(self.invoices_dir):
            os.makedirs(self.invoices_dir)
            print(f"Created directory: {self.invoices_dir}")
    
    def generate_invoice_pdf(self, invoice_data):
        """Generate PDF invoice from invoice data"""
        try:
            # Create PDF instance
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font('Arial', 'B', 16)
            
            # Header
            self.add_header(pdf, invoice_data)
            
            # Invoice details
            self.add_invoice_details(pdf, invoice_data)
            
            # Customer information
            self.add_customer_info(pdf, invoice_data)
            
            # Product details
            self.add_product_details(pdf, invoice_data)
            
            # Payment information
            self.add_payment_info(pdf, invoice_data)
            
            # Footer
            self.add_footer(pdf)
            
            # Save PDF
            pdf_filename = f"{invoice_data['invoice_id']}.pdf"
            pdf_path = os.path.join(self.invoices_dir, pdf_filename)
            pdf.output(pdf_path)
            
            return {
                'success': True,
                'pdf_path': pdf_path,
                'filename': pdf_filename
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def add_header(self, pdf, invoice_data):
        """Add header with logo and store name"""
        # Store name/logo area
        pdf.set_font('Arial', 'B', 20)
        pdf.cell(0, 15, 'LOCAL BILLING SYSTEM', 0, 1, 'C')
        
        pdf.set_font('Arial', '', 12)
        pdf.cell(0, 8, 'Complete Local Billing Solution', 0, 1, 'C')
        
        # Add some space
        pdf.ln(10)
        
        # Horizontal line
        pdf.set_draw_color(0, 0, 0)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(10)
    
    def add_invoice_details(self, pdf, invoice_data):
        """Add invoice number and date"""
        current_y = pdf.get_y()
        
        # Invoice details on the right
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(120, 10, '', 0, 0)  # Space
        pdf.cell(70, 10, 'INVOICE', 0, 1, 'R')
        
        pdf.set_font('Arial', '', 11)
        pdf.cell(120, 8, '', 0, 0)
        pdf.cell(70, 8, f"Invoice #: {invoice_data['invoice_id']}", 0, 1, 'R')
        
        pdf.cell(120, 8, '', 0, 0)
        pdf.cell(70, 8, f"Date: {invoice_data['invoice_date']}", 0, 1, 'R')
        
        pdf.cell(120, 8, '', 0, 0)
        pdf.cell(70, 8, f"Time: {datetime.now().strftime('%H:%M:%S')}", 0, 1, 'R')
        
        pdf.ln(10)
    
    def add_customer_info(self, pdf, invoice_data):
        """Add customer information"""
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, 'BILL TO:', 0, 1)
        
        pdf.set_font('Arial', '', 11)
        pdf.cell(0, 8, f"Customer: {invoice_data['customer_name']}", 0, 1)
        pdf.cell(0, 8, f"Phone: {invoice_data['customer_phone']}", 0, 1)
        
        pdf.ln(10)
    
    def add_multi_product_details(self, pdf, invoice_data):
        """Add multiple products in table format"""
        # Table headers
        pdf.set_font('Arial', 'B', 10)
        pdf.set_fill_color(230, 230, 230)
        
        # Header row
        pdf.cell(50, 10, 'Product', 1, 0, 'C', True)
        pdf.cell(30, 10, 'Category', 1, 0, 'C', True)
        pdf.cell(15, 10, 'Qty', 1, 0, 'C', True)
        pdf.cell(25, 10, 'Unit Price', 1, 0, 'C', True)
        pdf.cell(20, 10, 'Disc%', 1, 0, 'C', True)
        pdf.cell(25, 10, 'Line Total', 1, 1, 'C', True)
        
        # Product rows
        pdf.set_font('Arial', '', 9)
        pdf.set_fill_color(255, 255, 255)
        
        total_invoice_amount = 0.0
        total_discount = 0.0
        
        for product in invoice_data['products']:
            subtotal = product['quantity'] * product['unit_price']
            discount_amount = subtotal * (product.get('discount_percent', 0) / 100)
            line_total = subtotal - discount_amount
            total_invoice_amount += line_total
            total_discount += discount_amount
            
            pdf.cell(50, 8, product['product_name'][:20], 1, 0, 'L')
            pdf.cell(30, 8, product['product_category'][:12], 1, 0, 'L')
            pdf.cell(15, 8, str(product['quantity']), 1, 0, 'C')
            pdf.cell(25, 8, f"Rs.{product['unit_price']:.2f}", 1, 0, 'R')
            pdf.cell(20, 8, f"{product.get('discount_percent', 0):.1f}%", 1, 0, 'C')
            pdf.cell(25, 8, f"Rs.{line_total:.2f}", 1, 1, 'R')
        
        pdf.ln(5)
        
        # Totals section
        self.add_multi_product_totals_section(pdf, total_invoice_amount, total_discount)
    
    def add_multi_product_totals_section(self, pdf, total_amount, total_discount):
        """Add totals section for multi-product invoice"""
        # Move to right side for totals
        pdf.cell(100, 8, '', 0, 0)
        
        # Subtotal (before discount)
        subtotal_before_discount = total_amount + total_discount
        pdf.set_font('Arial', '', 11)
        pdf.cell(25, 8, 'Subtotal:', 0, 0, 'R')
        pdf.cell(30, 8, f"Rs.{subtotal_before_discount:.2f}", 0, 1, 'R')
        
        # Total Discount
        if total_discount > 0:
            pdf.cell(100, 8, '', 0, 0)
            pdf.cell(25, 8, 'Total Discount:', 0, 0, 'R')
            pdf.cell(30, 8, f"Rs.{total_discount:.2f}", 0, 1, 'R')
        
        # Final Total
        pdf.cell(100, 8, '', 0, 0)
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(25, 10, 'TOTAL:', 1, 0, 'R')
        pdf.cell(30, 10, f"Rs.{total_amount:.2f}", 1, 1, 'R')
        
        pdf.ln(10)
    
    def add_product_details(self, pdf, invoice_data):
        """Add product details in table format"""
        # Table headers
        pdf.set_font('Arial', 'B', 11)
        pdf.set_fill_color(230, 230, 230)
        
        # Header row
        pdf.cell(60, 10, 'Product', 1, 0, 'C', True)
        pdf.cell(40, 10, 'Category', 1, 0, 'C', True)
        pdf.cell(20, 10, 'Qty', 1, 0, 'C', True)
        pdf.cell(30, 10, 'Unit Price', 1, 0, 'C', True)
        pdf.cell(30, 10, 'Amount', 1, 1, 'C', True)
        
        # Product row
        pdf.set_font('Arial', '', 10)
        pdf.set_fill_color(255, 255, 255)
        
        subtotal = invoice_data['quantity'] * invoice_data['unit_price']
        
        pdf.cell(60, 10, invoice_data['product_name'][:25], 1, 0, 'L')
        pdf.cell(40, 10, invoice_data['product_category'][:15], 1, 0, 'L')
        pdf.cell(20, 10, str(invoice_data['quantity']), 1, 0, 'C')
        pdf.cell(30, 10, f"Rs.{invoice_data['unit_price']:.2f}", 1, 0, 'R')
        pdf.cell(30, 10, f"Rs.{subtotal:.2f}", 1, 1, 'R')
        
        pdf.ln(5)
        
        # Totals section
        self.add_totals_section(pdf, invoice_data, subtotal)
    
    def add_totals_section(self, pdf, invoice_data, subtotal):
        """Add totals, discount, and final amount"""
        # Move to right side for totals
        pdf.cell(120, 8, '', 0, 0)
        
        # Subtotal
        pdf.set_font('Arial', '', 11)
        pdf.cell(30, 8, 'Subtotal:', 0, 0, 'R')
        pdf.cell(30, 8, f"Rs.{subtotal:.2f}", 0, 1, 'R')
        
        # Discount
        discount_percent = invoice_data.get('discount_percent', 0)
        discount_amount = subtotal * (discount_percent / 100)
        
        if discount_percent > 0:
            pdf.cell(120, 8, '', 0, 0)
            pdf.cell(30, 8, f'Discount ({discount_percent}%):', 0, 0, 'R')
            pdf.cell(30, 8, f"Rs.{discount_amount:.2f}", 0, 1, 'R')
        
        # Total
        pdf.cell(120, 8, '', 0, 0)
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(30, 10, 'TOTAL:', 1, 0, 'R')
        pdf.cell(30, 10, f"Rs.{invoice_data['total_amount']:.2f}", 1, 1, 'R')
        
        pdf.ln(10)
    
    def add_payment_info(self, pdf, invoice_data):
        """Add payment information"""
        pdf.set_font('Arial', 'B', 11)
        pdf.cell(0, 8, f"Payment Mode: {invoice_data['payment_mode']}", 0, 1)
        
        # Payment status
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 8, "Payment Status: PAID", 0, 1)
        
        pdf.ln(10)
    
    def add_footer(self, pdf):
        """Add footer with thank you message"""
        # Move to bottom area
        pdf.ln(20)
        
        # Horizontal line
        pdf.set_draw_color(0, 0, 0)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(5)
        
        # Thank you message
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, 'Thank you for your purchase!', 0, 1, 'C')
        
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 8, 'This is a computer generated invoice.', 0, 1, 'C')
        
        # Add generation timestamp
        pdf.set_font('Arial', '', 8)
        pdf.cell(0, 8, f'Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', 0, 1, 'C')

    def generate_multi_product_invoice_pdf(self, invoice_data):
        """Generate PDF invoice from multi-product invoice data"""
        try:
            # Create PDF instance
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font('Arial', 'B', 16)
            
            # Header
            self.add_header(pdf, invoice_data)
            
            # Invoice details
            self.add_invoice_details(pdf, invoice_data)
            
            # Customer information
            self.add_customer_info(pdf, invoice_data)
            
            # Product details (multiple products)
            self.add_multi_product_details(pdf, invoice_data)
            
            # Payment information
            self.add_payment_info(pdf, invoice_data)
            
            # Footer
            self.add_footer(pdf)
            
            # Save PDF
            pdf_filename = f"{invoice_data['invoice_id']}.pdf"
            pdf_path = os.path.join(self.invoices_dir, pdf_filename)
            pdf.output(pdf_path)
            
            return {
                'success': True,
                'pdf_path': pdf_path,
                'filename': pdf_filename
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    """Future: Add email functionality if needed"""
    def __init__(self):
        pass
    
    def send_invoice_email(self, pdf_path, customer_email):
        """Send invoice via email (placeholder for future implementation)"""
        # Placeholder for email functionality
        pass