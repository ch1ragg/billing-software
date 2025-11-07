#!/usr/bin/env python3
"""
Test Professional PDF Invoice Format
"""

from pdf_generator_professional import InvoicePDFGenerator

def test_professional_pdf():
    print("🧾 Testing Professional PDF Invoice Format")
    print("=" * 50)
    
    pdf_gen = InvoicePDFGenerator()
    
    # Test with multi-product invoice
    test_data = {
        'invoice_id': 'INV-20251106-TEST',
        'invoice_date': '2025-11-06',
        'customer_name': 'Ramesh Kumar',
        'customer_phone': '9876543210',
        'products': [
            {
                'product_name': 'Wooden Dining Table',
                'product_category': 'Furniture',
                'quantity': 1,
                'unit_price': 25000.0,
                'discount_percent': 8.0
            },
            {
                'product_name': 'Dining Chairs (Set of 4)',
                'product_category': 'Furniture', 
                'quantity': 1,
                'unit_price': 12000.0,
                'discount_percent': 5.0
            },
            {
                'product_name': 'Table Runner',
                'product_category': 'Home Decor',
                'quantity': 2,
                'unit_price': 800.0,
                'discount_percent': 0.0
            }
        ],
        'payment_mode': 'UPI',
        'total_amount': 35600.0
    }
    
    print("🏪 Company: Vijayalaxmi Furnishings")
    print(f"👤 Customer: {test_data['customer_name']}")
    print(f"📱 Phone: {test_data['customer_phone']}")
    print(f"📦 Products: {len(test_data['products'])}")
    
    for i, product in enumerate(test_data['products'], 1):
        subtotal = product['quantity'] * product['unit_price']
        discount = subtotal * (product['discount_percent'] / 100)
        line_total = subtotal - discount
        print(f"  {i}. {product['product_name']}: {product['quantity']} x Rs.{product['unit_price']:.2f} = Rs.{line_total:.2f}")
    
    print(f"💰 Total: Rs.{test_data['total_amount']:.2f}")
    
    # Generate PDF
    print(f"\n📄 Generating professional PDF...")
    result = pdf_gen.generate_multi_product_invoice_pdf(test_data)
    
    if result['success']:
        print(f"✅ PDF generated successfully!")
        print(f"📁 File: {result['pdf_path']}")
        
        # Check file size
        import os
        file_size = os.path.getsize(result['pdf_path'])
        print(f"📊 File size: {file_size} bytes")
        
    else:
        print(f"❌ PDF generation failed: {result['error']}")

if __name__ == "__main__":
    test_professional_pdf()