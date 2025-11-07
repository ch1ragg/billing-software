"""
Tally XML Parser for Billing System
Parses Tally Prime XML exports and converts to our billing format
"""
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Dict, List, Any
import json

class TallyXMLParser:
    def __init__(self):
        self.namespace = {'UDF': 'TallyUDF'}
    
    def parse_xml_file(self, xml_file_path: str) -> Dict[str, Any]:
        """Parse a Tally XML file and extract invoice data"""
        try:
            tree = ET.parse(xml_file_path)
            root = tree.getroot()
            
            # Find the voucher element
            voucher = root.find('.//VOUCHER')
            if voucher is None:
                raise ValueError("No voucher found in XML")
            
            return self.parse_voucher(voucher)
        
        except ET.ParseError as e:
            raise ValueError(f"Invalid XML format: {e}")
    
    def parse_voucher(self, voucher: ET.Element) -> Dict[str, Any]:
        """Parse voucher element and extract all relevant data"""
        
        # Basic voucher information
        invoice_data = {
            'invoice_id': self.get_text(voucher, 'VOUCHERNUMBER'),
            'date': self.parse_date(self.get_text(voucher, 'DATE')),
            'customer_name': self.get_text(voucher, 'PARTYNAME'),
            'customer_gstin': self.get_text(voucher, 'CMPGSTIN'),
            'place_of_supply': self.get_text(voucher, 'PLACEOFSUPPLY'),
            'voucher_type': self.get_text(voucher, 'VOUCHERTYPENAME'),
            'narration': self.get_text(voucher, 'NARRATION')
        }
        
        # Parse products/inventory items
        products = self.parse_inventory_items(voucher)
        invoice_data['products'] = products
        
        # Parse GST and ledger entries
        gst_details = self.parse_gst_details(voucher)
        invoice_data['gst_details'] = gst_details
        
        # Calculate totals
        totals = self.calculate_totals(voucher)
        invoice_data.update(totals)
        
        return invoice_data
    
    def parse_inventory_items(self, voucher: ET.Element) -> List[Dict[str, Any]]:
        """Parse all inventory items from the voucher"""
        products = []
        
        for item in voucher.findall('.//ALLINVENTORYENTRIES.LIST'):
            product = {
                'name': self.get_text(item, 'STOCKITEMNAME'),
                'hsn_code': self.get_text(item, 'GSTHSNNAME'),
                'hsn_description': self.get_text(item, 'GSTHSNDESCRIPTION'),
                'quantity': self.parse_quantity(self.get_text(item, 'ACTUALQTY')),
                'unit': self.extract_unit(self.get_text(item, 'ACTUALQTY')),
                'rate': self.parse_amount(self.get_text(item, 'RATE')),
                'amount': float(self.get_text(item, 'AMOUNT', '0')),
                'rate_with_tax': self.parse_amount(self.get_text(item, 'INCLVATRATE'))
            }
            
            # Parse GST rates for this item
            product['gst_rates'] = self.parse_item_gst_rates(item)
            products.append(product)
        
        return products
    
    def parse_item_gst_rates(self, item: ET.Element) -> Dict[str, float]:
        """Parse GST rates for a specific item"""
        gst_rates = {'CGST': 0, 'SGST': 0, 'IGST': 0, 'CESS': 0}
        
        for rate_detail in item.findall('.//RATEDETAILS.LIST'):
            duty_head = self.get_text(rate_detail, 'GSTRATEDUTYHEAD')
            rate = float(self.get_text(rate_detail, 'GSTRATE', '0'))
            
            if duty_head in gst_rates:
                gst_rates[duty_head] = rate
        
        return gst_rates
    
    def parse_gst_details(self, voucher: ET.Element) -> Dict[str, Any]:
        """Parse GST details from ledger entries"""
        gst_details = {
            'cgst_amount': 0,
            'sgst_amount': 0, 
            'igst_amount': 0,
            'total_gst': 0
        }
        
        for ledger in voucher.findall('.//LEDGERENTRIES.LIST'):
            ledger_name = self.get_text(ledger, 'LEDGERNAME')
            amount = float(self.get_text(ledger, 'AMOUNT', '0'))
            
            if ledger_name == 'CGST':
                gst_details['cgst_amount'] = amount
            elif ledger_name == 'SGST':
                gst_details['sgst_amount'] = amount
            elif ledger_name == 'IGST':
                gst_details['igst_amount'] = amount
        
        gst_details['total_gst'] = (gst_details['cgst_amount'] + 
                                  gst_details['sgst_amount'] + 
                                  gst_details['igst_amount'])
        
        return gst_details
    
    def calculate_totals(self, voucher: ET.Element) -> Dict[str, float]:
        """Calculate various totals from the voucher"""
        totals = {
            'subtotal': 0,
            'total_tax': 0,
            'round_off': 0,
            'grand_total': 0
        }
        
        # Calculate subtotal from inventory items
        for item in voucher.findall('.//ALLINVENTORYENTRIES.LIST'):
            amount = float(self.get_text(item, 'AMOUNT', '0'))
            totals['subtotal'] += amount
        
        # Get round-off from ledger
        for ledger in voucher.findall('.//LEDGERENTRIES.LIST'):
            ledger_name = self.get_text(ledger, 'LEDGERNAME')
            amount = float(self.get_text(ledger, 'AMOUNT', '0'))
            
            if ledger_name == 'Round-Off':
                totals['round_off'] = amount
            elif ledger_name in ['CGST', 'SGST', 'IGST']:
                totals['total_tax'] += amount
        
        totals['grand_total'] = totals['subtotal'] + totals['total_tax'] + totals['round_off']
        
        return totals
    
    def get_text(self, element: ET.Element, tag: str, default: str = '') -> str:
        """Safely get text content from XML element"""
        found = element.find(f'.//{tag}')
        return found.text if found is not None and found.text else default
    
    def parse_date(self, date_str: str) -> str:
        """Convert Tally date format (YYYYMMDD) to standard format"""
        if len(date_str) == 8:
            try:
                date_obj = datetime.strptime(date_str, '%Y%m%d')
                return date_obj.strftime('%Y-%m-%d')
            except ValueError:
                pass
        return date_str
    
    def parse_quantity(self, qty_str: str) -> float:
        """Extract numeric quantity from string like '1 Pcs'"""
        try:
            return float(qty_str.split()[0])
        except (ValueError, IndexError):
            return 0.0
    
    def extract_unit(self, qty_str: str) -> str:
        """Extract unit from string like '1 Pcs'"""
        try:
            parts = qty_str.split()
            return parts[1] if len(parts) > 1 else 'Pcs'
        except IndexError:
            return 'Pcs'
    
    def parse_amount(self, amount_str: str) -> float:
        """Parse amount from string like '123.81/Pcs'"""
        try:
            return float(amount_str.split('/')[0])
        except (ValueError, IndexError):
            return 0.0
    
    def convert_to_our_format(self, tally_data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert parsed Tally data to our billing system format"""
        
        our_format = {
            'invoice_id': tally_data['invoice_id'],
            'date': tally_data['date'],
            'customer_name': tally_data['customer_name'],
            'customer_phone': '',  # Not available in Tally export
            'customer_address': tally_data['place_of_supply'],
            'products': [],
            'subtotal': tally_data['subtotal'],
            'discount_percentage': 0,  # Calculate if needed
            'discount_amount': 0,
            'tax_rate': 0,  # Will calculate total rate
            'tax_amount': tally_data['total_tax'],
            'total_amount': abs(tally_data['grand_total']),  # Tally uses negative for cash
            'payment_method': 'Cash' if tally_data['customer_name'] == 'Cash' else 'Other',
            'source': 'Tally Import',
            'gst_details': tally_data['gst_details']
        }
        
        # Convert products
        for product in tally_data['products']:
            our_product = {
                'name': product['name'],
                'category': self.map_hsn_to_category(product['hsn_code']),
                'quantity': product['quantity'],
                'unit_price': product['rate'],
                'total': product['amount'],
                'hsn_code': product['hsn_code'],
                'gst_rate': sum(product['gst_rates'].values())
            }
            our_format['products'].append(our_product)
        
        # Calculate overall tax rate
        if our_format['subtotal'] > 0:
            our_format['tax_rate'] = (our_format['tax_amount'] / our_format['subtotal']) * 100
        
        return our_format
    
    def map_hsn_to_category(self, hsn_code: str) -> str:
        """Map HSN code to our product categories"""
        hsn_mapping = {
            '6304': 'Textiles',
            '5209': 'Textiles', 
            '6302': 'Home Furnishing',
            '5208': 'Cotton Products',
            '6301': 'Blankets',
            '6303': 'Curtains'
        }
        return hsn_mapping.get(hsn_code, 'General')


def test_parser():
    """Test the parser with the provided XML file"""
    parser = TallyXMLParser()
    
    try:
        # Parse the XML file
        xml_path = r"c:\Users\ChiragShah\Downloads\Sales_7336.xml"
        tally_data = parser.parse_xml_file(xml_path)
        
        print("=== Tally Data Parsed ===")
        print(json.dumps(tally_data, indent=2))
        
        print("\n=== Converted to Our Format ===")
        our_format = parser.convert_to_our_format(tally_data)
        print(json.dumps(our_format, indent=2))
        
        return our_format
        
    except Exception as e:
        print(f"Error parsing XML: {e}")
        return None


if __name__ == "__main__":
    test_parser()