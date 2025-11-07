#!/usr/bin/env python3
"""
Test Multi-Product Invoice System
"""

from billing import BillingManager

def test_multi_product_invoice():
    print("🧾 Testing Multi-Product Invoice System")
    print("=" * 50)
    
    bm = BillingManager()
    
    # Test data with multiple products
    test_invoice_data = {
        'customer_name': 'John Doe',
        'customer_phone': '9876543210',
        'products': [
            {
                'product_category': 'Electronics',
                'product_name': 'Smartphone',
                'quantity': 1,
                'unit_price': 15000.0,
                'discount_percent': 5.0
            },
            {
                'product_category': 'Electronics',
                'product_name': 'Phone Case',
                'quantity': 2,
                'unit_price': 500.0,
                'discount_percent': 10.0
            },
            {
                'product_category': 'Electronics',
                'product_name': 'Screen Protector',
                'quantity': 1,
                'unit_price': 200.0,
                'discount_percent': 0.0
            }
        ],
        'payment_mode': 'UPI',
        'total_amount': 0  # Will be calculated
    }
    
    print("📱 Creating multi-product invoice...")
    print(f"Customer: {test_invoice_data['customer_name']}")
    print(f"Products: {len(test_invoice_data['products'])}")
    
    for i, product in enumerate(test_invoice_data['products'], 1):
        subtotal = product['quantity'] * product['unit_price']
        discount = subtotal * (product['discount_percent'] / 100)
        line_total = subtotal - discount
        print(f"  {i}. {product['product_name']}: {product['quantity']} x Rs.{product['unit_price']:.2f} = Rs.{line_total:.2f}")
    
    # Create the invoice
    result = bm.create_multi_product_invoice(test_invoice_data)
    
    if result['success']:
        print(f"\n✅ Invoice created successfully!")
        print(f"📄 Invoice ID: {result['invoice_id']}")
        print(f"💰 Total Amount: Rs.{result['total_amount']:.2f}")
        print(f"📁 CSV File: {result['csv_file']}")
        
        if 'pdf_file' in result:
            print(f"📄 PDF File: {result['pdf_file']}")
        elif 'pdf_error' in result:
            print(f"⚠️ PDF Error: {result['pdf_error']}")
        
        print(f"\n📊 Records created: {len(result['records'])}")
        
    else:
        print(f"❌ Error: {result.get('error')}")
    
    # Test warehouse loading
    print(f"\n🗂️ Testing warehouse integration...")
    from warehouse_manager import WarehouseManager
    
    wm = WarehouseManager()
    load_result = wm.load_csv_to_duckdb()
    
    if load_result:
        print("✅ Data loaded to warehouse")
        
        # Get summary
        summary = wm.get_sales_summary()
        if summary:
            print(f"📈 Total Sales: Rs.{summary['total_sales']:.2f}")
            print(f"📊 Total Bills: {summary['total_bills']}")
            print(f"📋 Average Bill: Rs.{summary['average_bill']:.2f}")
    else:
        print("❌ Failed to load data to warehouse")

if __name__ == "__main__":
    test_multi_product_invoice()