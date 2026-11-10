"""
QR Code Generator for Restaurant Tables
"""

import qrcode
import os
from database.connection import execute_query_dict, execute_query

class QRCodeGenerator:
    """Generates QR codes for tables"""
    
    def __init__(self, base_url="http://localhost:5173"):
        self.base_url = base_url.rstrip("/")
        self.qr_dir = "static/qr_codes"
        
        if not os.path.exists(self.qr_dir):
            os.makedirs(self.qr_dir)
            print(f"📁 Created: {self.qr_dir}")
    
    def generate_table_qr_codes(self):
        """Generate QR codes for all tables"""
        
        print("\n" + "="*60)
        print("📱 GENERATING QR CODES")
        print("="*60 + "\n")
        
        tables = execute_query_dict(
            "SELECT table_id, table_number FROM tables WHERE is_active = TRUE"
        )
        
        if not tables:
            print("❌ No tables found\n")
            return
        
        print(f"Found {len(tables)} tables\n")
        
        generated = 0
        for table in tables:
            if self.generate_qr_for_table(table['table_id'], table['table_number']):
                generated += 1
        
        print(f"\n✅ Generated {generated}/{len(tables)} QR codes!\n")
        self.print_instructions()
    
    def generate_qr_for_table(self, table_id, table_number):
        """Generate QR code for specific table"""
        try:
            # Build URL with table_id
            table_url = f"{self.base_url}/?table_id={table_id}"

            # Auto-add ngrok browser warning bypass for ngrok tunnels (free tier shows interstitial)
            if "ngrok" in self.base_url:
                table_url += "&ngrok-skip-browser-warning=true"

            print(f"  Encoding: {table_url}")
            
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            
            qr.add_data(table_url)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            
            filename = f"table_{table_number}_qr.png"
            filepath = os.path.join(self.qr_dir, filename)
            img.save(filepath)
            
            execute_query(
                "UPDATE tables SET qr_code_path = %s WHERE table_id = %s",
                (filepath, table_id)
            )
            
            print(f"✅ {table_number}: {filepath}")
            return True
            
        except Exception as error:
            print(f"❌ {table_number}: {error}")
            return False
    
    def print_instructions(self):
        print("="*60)
        print("📋 INSTRUCTIONS:")
        print("  1. Check: static/qr_codes/")
        print("  2. Print QR codes")
        print("  3. Place on tables")
        print("  4. Test: http://localhost:8501/?table_id=1")
        print("="*60 + "\n")

if __name__ == "__main__":
    generator = QRCodeGenerator()
    generator.generate_table_qr_codes()