"""
Regenerate QR codes with a given base URL.
Usage: python regen_qr.py https://your-ngrok-url.ngrok-free.app
"""
import sys
import os
from dotenv import load_dotenv

load_dotenv()

base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8501"
base_url = base_url.rstrip("/")

print(f"Base URL: {base_url}")

from utils.qr_generator import QRCodeGenerator

gen = QRCodeGenerator(base_url=base_url)
gen.generate_table_qr_codes()

# Verify what was written
print("\nVerifying encoded URLs:")
from database.connection import execute_query_dict
tables = execute_query_dict("SELECT table_id, table_number FROM tables WHERE is_active = TRUE")
for t in tables:
    url = base_url + "/?table_id=" + str(t["table_id"])
    print("  " + t["table_number"] + " => " + url)
