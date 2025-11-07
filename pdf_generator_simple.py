from fpdf import FPDF
import os
from datetime import datetime

class InvoicePDFGenerator:
    def __init__(self, invoices_dir="invoices"):
        print(f"Initializing PDF generator with dir: {invoices_dir}")
        self.invoices_dir = str(invoices_dir)
        self.ensure_invoices_directory()
        print(f"PDF generator initialized with invoices_dir: {self.invoices_dir}")
    
    def ensure_invoices_directory(self):
        """Create invoices directory if it doesn't exist"""
        if not os.path.exists(self.invoices_dir):
            os.makedirs(self.invoices_dir)
            print(f"Created directory: {self.invoices_dir}")
    
    def generate_multi_product_invoice_pdf(self, invoice_data):
        """Generate PDF invoice from multi-product invoice data"""
        try:
            print(f"Generating PDF in directory: {self.invoices_dir}")
            
            # Create simple PDF for now
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font('Arial', 'B', 16)
            pdf.cell(0, 10, f"Invoice: {invoice_data['invoice_id']}", 0, 1, 'C')
            
            pdf.set_font('Arial', '', 12)
            pdf.cell(0, 10, f"Customer: {invoice_data['customer_name']}", 0, 1)
            pdf.cell(0, 10, f"Phone: {invoice_data['customer_phone']}", 0, 1)
            pdf.cell(0, 10, f"Date: {invoice_data['invoice_date']}", 0, 1)
            pdf.ln(10)
            
            # Product header
            pdf.set_font('Arial', 'B', 12)
            pdf.cell(0, 10, "Products:", 0, 1)
            
            # Products
            pdf.set_font('Arial', '', 10)
            for i, product in enumerate(invoice_data['products'], 1):
                line_total = product['quantity'] * product['unit_price'] * (1 - product.get('discount_percent', 0) / 100)
                pdf.cell(0, 8, f"{i}. {product['product_name']} - Qty: {product['quantity']} - Rs.{line_total:.2f}", 0, 1)
            
            pdf.ln(10)
            pdf.set_font('Arial', 'B', 14)
            pdf.cell(0, 10, f"Total: Rs.{invoice_data['total_amount']:.2f}", 0, 1)
            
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
            print(f"PDF generation error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def generate_invoice_pdf(self, invoice_data):
        """Generate PDF for single product invoice"""
        return self.generate_multi_product_invoice_pdf({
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
            'total_amount': invoice_data['total_amount']
        })