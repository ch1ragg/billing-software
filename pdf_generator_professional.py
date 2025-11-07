from fpdf import FPDF
import os
from datetime import datetime

class InvoicePDFGenerator:
    def __init__(self, invoices_dir="invoices"):
        self.invoices_dir = str(invoices_dir)
        self.ensure_invoices_directory()
    
    def ensure_invoices_directory(self):
        """Create invoices directory if it doesn't exist"""
        if not os.path.exists(self.invoices_dir):
            os.makedirs(self.invoices_dir)
    
    def generate_multi_product_invoice_pdf(self, invoice_data):
        """Generate professional PDF invoice with proper layout"""
        try:
            # Create PDF instance
            pdf = FPDF()
            pdf.add_page()
            
            # Header section
            self.add_company_header(pdf)
            
            # Invoice details and customer info
            self.add_invoice_and_customer_details(pdf, invoice_data)
            
            # Products table
            self.add_products_table(pdf, invoice_data)
            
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
    
    def add_company_header(self, pdf):
        """Add company header at the top"""
        # Company name
        pdf.set_font('Arial', 'B', 18)
        pdf.cell(0, 12, 'Vijayalaxmi Furnishings', 0, 1, 'C')
        
        # Address
        pdf.set_font('Arial', '', 12)
        pdf.cell(0, 8, 'Station Road, Gadag', 0, 1, 'C')
        
        # GSTIN
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 6, 'GSTIN: 29ABCDE1234F1Z5', 0, 1, 'C')
        
        # Separator line
        pdf.ln(8)
        pdf.line(15, pdf.get_y(), 195, pdf.get_y())
        pdf.ln(10)
    
    def add_invoice_and_customer_details(self, pdf, invoice_data):
        """Add invoice details (left) and customer info (right)"""
        current_y = pdf.get_y()
        
        # Left side - Invoice Details
        pdf.set_xy(15, current_y)
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, 'INVOICE', 0, 1)
        
        pdf.set_x(15)
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 6, f"Invoice No: {invoice_data['invoice_id']}", 0, 1)
        
        pdf.set_x(15)
        pdf.cell(0, 6, f"Date: {invoice_data['invoice_date']}", 0, 1)
        
        pdf.set_x(15)
        pdf.cell(0, 6, f"Time: {datetime.now().strftime('%H:%M:%S')}", 0, 1)
        
        # Right side - Customer Details
        pdf.set_xy(110, current_y)
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, 'BILL TO', 0, 1)
        
        pdf.set_xy(110, current_y + 8)
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 6, f"Customer: {invoice_data['customer_name']}", 0, 1)
        
        pdf.set_xy(110, current_y + 14)
        pdf.cell(0, 6, f"Phone: {invoice_data['customer_phone']}", 0, 1)
        
        # Move down after both sections
        pdf.ln(25)
    
    def add_products_table(self, pdf, invoice_data):
        """Add professional products table"""
        # Table header with background
        pdf.set_font('Arial', 'B', 10)
        pdf.set_fill_color(240, 240, 240)
        
        # Header row
        pdf.cell(10, 10, 'S.No', 1, 0, 'C', True)
        pdf.cell(60, 10, 'Product Description', 1, 0, 'C', True)
        pdf.cell(30, 10, 'Category', 1, 0, 'C', True)
        pdf.cell(15, 10, 'Qty', 1, 0, 'C', True)
        pdf.cell(25, 10, 'Rate (Rs.)', 1, 0, 'C', True)
        pdf.cell(20, 10, 'Disc %', 1, 0, 'C', True)
        pdf.cell(30, 10, 'Amount (Rs.)', 1, 1, 'C', True)
        
        # Product rows
        pdf.set_font('Arial', '', 9)
        pdf.set_fill_color(255, 255, 255)
        
        total_before_discount = 0.0
        total_discount = 0.0
        final_total = 0.0
        
        for i, product in enumerate(invoice_data['products'], 1):
            # Calculate amounts
            subtotal = product['quantity'] * product['unit_price']
            discount_percent = product.get('discount_percent', 0)
            discount_amount = subtotal * (discount_percent / 100)
            line_total = subtotal - discount_amount
            
            total_before_discount += subtotal
            total_discount += discount_amount
            final_total += line_total
            
            # Alternate row colors
            if i % 2 == 0:
                pdf.set_fill_color(248, 248, 248)
            else:
                pdf.set_fill_color(255, 255, 255)
            
            # Row data
            pdf.cell(10, 8, str(i), 1, 0, 'C', True)
            pdf.cell(60, 8, product['product_name'][:35], 1, 0, 'L', True)
            pdf.cell(30, 8, product['product_category'][:18], 1, 0, 'L', True)
            pdf.cell(15, 8, str(product['quantity']), 1, 0, 'C', True)
            pdf.cell(25, 8, f"{product['unit_price']:.2f}", 1, 0, 'R', True)
            pdf.cell(20, 8, f"{discount_percent:.1f}%", 1, 0, 'C', True)
            pdf.cell(30, 8, f"{line_total:.2f}", 1, 1, 'R', True)
        
        # Summary section
        pdf.ln(5)
        self.add_invoice_summary(pdf, total_before_discount, total_discount, final_total, invoice_data)
    
    def add_invoice_summary(self, pdf, subtotal, total_discount, final_total, invoice_data):
        """Add invoice summary with totals"""
        # Move to right side for summary
        summary_x = 120
        
        # Subtotal
        pdf.set_xy(summary_x, pdf.get_y())
        pdf.set_font('Arial', '', 11)
        pdf.cell(40, 8, 'Subtotal:', 0, 0, 'R')
        pdf.cell(30, 8, f"Rs. {subtotal:.2f}", 0, 1, 'R')
        
        # Discount
        if total_discount > 0:
            pdf.set_xy(summary_x, pdf.get_y())
            pdf.cell(40, 8, 'Total Discount:', 0, 0, 'R')
            pdf.cell(30, 8, f"Rs. {total_discount:.2f}", 0, 1, 'R')
        
        # Draw line above total
        pdf.ln(2)
        current_y = pdf.get_y()
        pdf.line(summary_x + 10, current_y, 200, current_y)
        pdf.ln(3)
        
        # Final total
        pdf.set_xy(summary_x, pdf.get_y())
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(40, 10, 'TOTAL:', 0, 0, 'R')
        pdf.cell(30, 10, f"Rs. {final_total:.2f}", 1, 1, 'R')
        
        # Payment mode
        pdf.ln(8)
        pdf.set_x(15)
        pdf.set_font('Arial', 'B', 11)
        pdf.cell(0, 8, f"Payment Mode: {invoice_data.get('payment_mode', 'Cash')}", 0, 1)
        
        # Payment status
        pdf.set_x(15)
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 6, "Payment Status: PAID", 0, 1)
    
    def add_footer(self, pdf):
        """Add footer with thank you message"""
        # Move to bottom area
        pdf.ln(15)
        
        # Separator line
        pdf.line(15, pdf.get_y(), 195, pdf.get_y())
        pdf.ln(8)
        
        # Thank you message
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 8, 'Thank you for your business!', 0, 1, 'C')
        
        pdf.set_font('Arial', '', 9)
        pdf.cell(0, 6, 'This is a computer generated invoice and does not require signature.', 0, 1, 'C')
        
        # Terms and conditions
        pdf.ln(5)
        pdf.set_font('Arial', '', 8)
        pdf.cell(0, 4, 'Terms & Conditions: Goods once sold will not be taken back or exchanged.', 0, 1, 'L')
        pdf.cell(0, 4, 'Subject to Gadag jurisdiction only.', 0, 1, 'L')
        
        # Generation timestamp
        pdf.ln(3)
        pdf.set_font('Arial', '', 7)
        pdf.cell(0, 4, f'Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', 0, 1, 'C')
    
    def generate_invoice_pdf(self, invoice_data):
        """Generate PDF for single product invoice (backward compatibility)"""
        # Convert single product to multi-product format
        multi_product_data = {
            'invoice_id': invoice_data['invoice_id'],
            'invoice_date': invoice_data['invoice_date'],
            'customer_name': invoice_data['customer_name'],
            'customer_phone': invoice_data['customer_phone'],
            'products': [{
                'product_name': invoice_data['product_name'],
                'product_category': invoice_data['product_category'],
                'quantity': invoice_data['quantity'],
                'unit_price': invoice_data['unit_price'],
                'discount_percent': invoice_data.get('discount_percent', 0)
            }],
            'payment_mode': invoice_data.get('payment_mode', 'Cash'),
            'total_amount': invoice_data['total_amount']
        }
        
        return self.generate_multi_product_invoice_pdf(multi_product_data)