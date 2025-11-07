"""
WhatsApp Integration for Billing System
Sends invoices via WhatsApp Web automation using pywhatkit
Includes PDF to image conversion for media sending
"""
import pywhatkit as kit
import os
import time
from datetime import datetime
import streamlit as st
import re
from pdf2image import convert_from_path
from PIL import Image
import tempfile

class WhatsAppSender:
    def __init__(self):
        self.delay_seconds = 15  # Time to wait before sending message
        self.temp_dir = tempfile.gettempdir()  # For storing converted images
        
    def convert_pdf_to_image(self, pdf_path: str) -> str:
        """
        Convert PDF to high-quality image
        Returns path to the converted image file
        """
        try:
            # Try using pdf2image first
            try:
                from pdf2image import convert_from_path
                images = convert_from_path(pdf_path, dpi=300, first_page=1, last_page=1)
                
                if images:
                    image = images[0]
                    pdf_name = os.path.splitext(os.path.basename(pdf_path))[0]
                    image_path = os.path.join(self.temp_dir, f"{pdf_name}_invoice.jpg")
                    image.save(image_path, "JPEG", quality=95, optimize=True)
                    return image_path
                    
            except Exception as pdf_error:
                # Fallback: Use alternative method
                raise Exception(f"PDF2Image failed: {str(pdf_error)}")
            
        except Exception as e:
            # Create a placeholder image with invoice info
            return self.create_fallback_image(pdf_path)
    
    def create_fallback_image(self, pdf_path: str) -> str:
        """
        Create a fallback image when PDF conversion fails
        """
        try:
            from PIL import Image, ImageDraw, ImageFont
            
            # Create a simple image with invoice information
            img = Image.new('RGB', (800, 600), color='white')
            draw = ImageDraw.Draw(img)
            
            try:
                # Try to use a better font
                font_large = ImageFont.truetype("arial.ttf", 24)
                font_medium = ImageFont.truetype("arial.ttf", 18)
                font_small = ImageFont.truetype("arial.ttf", 14)
            except:
                # Use default font if arial not available
                font_large = ImageFont.load_default()
                font_medium = ImageFont.load_default()
                font_small = ImageFont.load_default()
            
            # Draw invoice placeholder
            draw.text((50, 50), "Vijayalaxmi Furnishings", font=font_large, fill='black')
            draw.text((50, 90), "Station Road, Gadag", font=font_medium, fill='gray')
            draw.text((50, 150), "Invoice PDF Ready", font=font_large, fill='blue')
            draw.text((50, 200), f"File: {os.path.basename(pdf_path)}", font=font_medium, fill='black')
            draw.text((50, 250), "Please download the PDF attachment", font=font_medium, fill='black')
            draw.text((50, 280), "for complete invoice details", font=font_medium, fill='black')
            
            # Save fallback image
            pdf_name = os.path.splitext(os.path.basename(pdf_path))[0]
            image_path = os.path.join(self.temp_dir, f"{pdf_name}_fallback.jpg")
            img.save(image_path, "JPEG", quality=90)
            
            return image_path
            
        except Exception as e:
            raise Exception(f"Fallback image creation failed: {str(e)}")
    
    def cleanup_temp_image(self, image_path: str):
        """Clean up temporary image file"""
        try:
            if os.path.exists(image_path):
                os.remove(image_path)
        except Exception:
            pass  # Ignore cleanup errors
        
    def validate_phone_number(self, phone: str) -> tuple[bool, str]:
        """
        Validate Indian phone number format
        Returns (is_valid, formatted_number)
        """
        # Remove any spaces, dashes, or special characters
        phone = re.sub(r'[^\d+]', '', phone)
        
        # Check if it already has country code
        if phone.startswith('+91'):
            phone_digits = phone[3:]
        elif phone.startswith('91') and len(phone) == 12:
            phone_digits = phone[2:]
        elif phone.startswith('0'):
            phone_digits = phone[1:]
        else:
            phone_digits = phone
        
        # Validate 10-digit mobile number
        if len(phone_digits) == 10 and phone_digits.isdigit():
            # Check if it starts with valid mobile prefixes (6,7,8,9)
            if phone_digits[0] in ['6', '7', '8', '9']:
                return True, f"+91{phone_digits}"
        
        return False, phone
    
    def create_message(self, invoice_data: dict) -> str:
        """Create WhatsApp message for the invoice"""
        customer_name = invoice_data.get('customer_name', 'Customer')
        invoice_id = invoice_data.get('invoice_id', 'N/A')
        total_amount = invoice_data.get('total_amount', 0)
        
        # Create a friendly message
        message = f"""Hi {customer_name}!

Your bill from *Vijayalaxmi Furnishings* is ready.

🧾 Invoice: {invoice_id}
💰 Total Amount: ₹{total_amount:.2f}

Thank you for shopping with us!

For any queries, please contact us.
- Vijayalaxmi Furnishings"""
        
        return message
    
    def send_invoice_whatsapp(self, phone_number: str, invoice_data: dict, pdf_path: str = None) -> tuple[bool, str]:
        """
        Send invoice via WhatsApp with PDF as image (or fallback)
        Returns (success, message)
        """
        try:
            # Validate phone number
            is_valid, formatted_phone = self.validate_phone_number(phone_number)
            if not is_valid:
                return False, f"Invalid phone number format: {phone_number}"
            
            # Create message
            message = self.create_message(invoice_data)
            
            # If PDF provided, try to convert to image and send
            if pdf_path and os.path.exists(pdf_path):
                try:
                    # Convert PDF to image (with fallback)
                    image_path = self.convert_pdf_to_image(pdf_path)
                    
                    # Send image with message
                    kit.sendwhats_image(
                        formatted_phone, 
                        image_path, 
                        message,
                        wait_time=8,
                        tab_close=False
                    )
                    
                    # Clean up temporary image
                    self.cleanup_temp_image(image_path)
                    
                    if "fallback" in image_path:
                        return True, f"Invoice notification sent to {formatted_phone} (PDF preview as image)"
                    else:
                        return True, f"Invoice image sent to {formatted_phone}"
                    
                except Exception as img_error:
                    # If image sending fails completely, fall back to text message
                    kit.sendwhatmsg_instantly(formatted_phone, 
                                            message + "\n\n📎 Please request PDF separately if needed.", 
                                            wait_time=8, tab_close=False)
                    return True, f"Text message sent to {formatted_phone} (Image sending failed)"
            else:
                # Send text message only
                kit.sendwhatmsg_instantly(formatted_phone, message, wait_time=8, tab_close=False)
                return True, f"WhatsApp message sent to {formatted_phone}"
            
        except Exception as e:
            return False, f"WhatsApp error: {str(e)}"
    
    def send_message_now(self, phone_number: str, message: str) -> tuple[bool, str]:
        """
        Send immediate message (opens WhatsApp Web)
        """
        try:
            # Validate phone number
            is_valid, formatted_phone = self.validate_phone_number(phone_number)
            if not is_valid:
                return False, f"Invalid phone number format: {phone_number}"
            
            # Send message immediately (opens WhatsApp Web)
            kit.sendwhatmsg_instantly(formatted_phone, message, wait_time=15, tab_close=True)
            
            return True, f"WhatsApp opened for {formatted_phone}"
            
        except Exception as e:
            return False, f"Error: {str(e)}"

def format_phone_display(phone: str) -> str:
    """Format phone number for display"""
    # Remove +91 if present
    if phone.startswith('+91'):
        phone = phone[3:]
    elif phone.startswith('91') and len(phone) == 12:
        phone = phone[2:]
    
    # Format as XXX XXX XXXX
    if len(phone) == 10:
        return f"{phone[:3]} {phone[3:6]} {phone[6:]}"
    return phone

def validate_phone_input(phone: str) -> tuple[bool, str, str]:
    """
    Validate phone input for Streamlit
    Returns (is_valid, error_message, formatted_number)
    """
    sender = WhatsAppSender()
    
    if not phone.strip():
        return False, "Phone number is required", ""
    
    is_valid, formatted = sender.validate_phone_number(phone)
    
    if not is_valid:
        return False, "Please enter a valid 10-digit mobile number", ""
    
    return True, "", formatted

# Test function
def test_whatsapp():
    """Test WhatsApp functionality including PDF conversion"""
    sender = WhatsAppSender()
    
    # Test phone validation
    test_numbers = [
        "9876543210",
        "+919876543210", 
        "09876543210",
        "919876543210",
        "98765 43210",
        "1234567890",  # Invalid
        "98765"        # Invalid
    ]
    
    print("=== Phone Number Validation Test ===")
    for number in test_numbers:
        is_valid, formatted = sender.validate_phone_number(number)
        print(f"{number:15} -> Valid: {is_valid:5} -> {formatted}")
    
    # Test message creation
    print("\n=== Message Creation Test ===")
    test_invoice = {
        'customer_name': 'John Doe',
        'invoice_id': 'INV-001',
        'total_amount': 550.00
    }
    
    message = sender.create_message(test_invoice)
    print("Generated Message:")
    print(message)
    
    # Test PDF conversion (if sample PDF exists)
    print("\n=== PDF Conversion Test ===")
    sample_pdf = "invoices"
    if os.path.exists(sample_pdf):
        pdf_files = [f for f in os.listdir(sample_pdf) if f.endswith('.pdf')]
        if pdf_files:
            test_pdf = os.path.join(sample_pdf, pdf_files[0])
            try:
                image_path = sender.convert_pdf_to_image(test_pdf)
                print(f"✅ PDF converted successfully: {image_path}")
                print(f"Image size: {os.path.getsize(image_path)} bytes")
                sender.cleanup_temp_image(image_path)
                print("✅ Cleanup completed")
            except Exception as e:
                print(f"❌ PDF conversion failed: {e}")
        else:
            print("No PDF files found in invoices folder")
    else:
        print("Invoices folder not found - generate an invoice first to test PDF conversion")

if __name__ == "__main__":
    test_whatsapp()