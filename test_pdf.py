#!/usr/bin/env python3
"""
Quick test script to debug PDF generation
"""

import os
import sys

# Test 1: Check FPDF import
print("Test 1: FPDF Import")
try:
    from fpdf import FPDF
    print("✅ FPDF imported successfully")
except Exception as e:
    print(f"❌ FPDF import failed: {e}")
    sys.exit(1)

# Test 2: Check our PDF generator import
print("\nTest 2: PDF Generator Import")
try:
    from pdf_generator import InvoicePDFGenerator
    print("✅ PDF Generator imported successfully")
except Exception as e:
    print(f"❌ PDF Generator import failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 3: Check directories
print("\nTest 3: Directory Check")
if not os.path.exists('invoices'):
    os.makedirs('invoices')
    print("✅ Created invoices directory")
else:
    print("✅ Invoices directory exists")

# Test 4: Test PDF generation
print("\nTest 4: PDF Generation Test")
try:
    pdf_gen = InvoicePDFGenerator()
    
    test_data = {
        'invoice_id': 'TEST-20251106-001',
        'invoice_date': '2025-11-06',
        'customer_name': 'Test Customer',
        'customer_phone': '9876543210',
        'product_category': 'Electronics',
        'product_name': 'Test Product',
        'quantity': 2,
        'unit_price': 150.0,
        'discount_percent': 15.0,
        'total_amount': 255.0,
        'payment_mode': 'UPI'
    }
    
    print("📄 Generating test PDF...")
    result = pdf_gen.generate_invoice_pdf(test_data)
    
    if result['success']:
        print(f"✅ PDF generated successfully: {result['pdf_path']}")
        print(f"📁 File size: {os.path.getsize(result['pdf_path'])} bytes")
    else:
        print(f"❌ PDF generation failed: {result['error']}")
        
except Exception as e:
    print(f"❌ PDF generation test failed: {e}")
    import traceback
    traceback.print_exc()

# Test 5: Check billing integration
print("\nTest 5: Billing Integration Test")
try:
    from billing import BillingManager
    
    bm = BillingManager()
    
    test_invoice_data = {
        'customer_name': 'Integration Test',
        'customer_phone': '9876543210',
        'product_category': 'Electronics',
        'product_name': 'Test Product',
        'quantity': 1,
        'unit_price': 100.0,
        'discount_percent': 10.0,
        'payment_mode': 'Cash'
    }
    
    print("🧾 Creating test invoice...")
    result = bm.create_invoice(test_invoice_data)
    
    if result['success']:
        print(f"✅ Invoice created successfully: {result['invoice_id']}")
        if 'pdf_file' in result:
            print(f"✅ PDF file: {result['pdf_file']}")
        elif 'pdf_error' in result:
            print(f"⚠️ PDF error: {result['pdf_error']}")
    else:
        print(f"❌ Invoice creation failed: {result.get('error')}")
        
except Exception as e:
    print(f"❌ Billing integration test failed: {e}")
    import traceback
    traceback.print_exc()

print(f"\n🎯 Test completed! Check the 'invoices' folder for generated PDFs.")