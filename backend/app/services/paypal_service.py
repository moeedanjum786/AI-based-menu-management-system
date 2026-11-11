import os
import requests
from typing import Optional, Dict, Any
from dotenv import load_dotenv

load_dotenv()

PAYPAL_CLIENT_ID = os.getenv("PAYPAL_CLIENT_ID", "")
PAYPAL_CLIENT_SECRET = os.getenv("PAYPAL_CLIENT_SECRET", "")
PAYPAL_ENV = os.getenv("PAYPAL_ENV", "sandbox")

BASE_URL = "https://api-m.sandbox.paypal.com" if PAYPAL_ENV == "sandbox" else "https://api-m.paypal.com"

# Fixed exchange rate for demo: 1 USD = 280 PKR
PKR_TO_USD_RATE = 280.0

def convert_pkr_to_usd(pkr_amount: float) -> float:
    """Converts Pakistani Rupee (PKR) amount to USD for PayPal processing."""
    if not pkr_amount or pkr_amount <= 0:
        return 1.00
    usd = round(pkr_amount / PKR_TO_USD_RATE, 2)
    return max(usd, 1.00) # PayPal minimum transaction is 1.00 USD

def get_paypal_access_token() -> Optional[str]:
    """Retrieves an OAuth2 access token from PayPal Sandbox."""
    if not PAYPAL_CLIENT_ID or not PAYPAL_CLIENT_SECRET:
        return None

    try:
        res = requests.post(
            f"{BASE_URL}/v1/oauth2/token",
            auth=(PAYPAL_CLIENT_ID, PAYPAL_CLIENT_SECRET),
            headers={"Accept": "application/json", "Accept-Language": "en_US"},
            data={"grant_type": "client_credentials"},
            timeout=10
        )
        if res.ok:
            return res.json().get("access_token")
        else:
            print(f"PayPal OAuth Error {res.status_code}: {res.text}")
    except Exception as e:
        print(f"Error connecting to PayPal OAuth: {e}")
    return None

def create_paypal_order(order_id: int, pkr_amount: float) -> Dict[str, Any]:
    """
    Creates a PayPal order using the Orders v2 REST API.
    Returns the PayPal order ID to the client SDK for approval.
    """
    token = get_paypal_access_token()
    usd_amount = convert_pkr_to_usd(pkr_amount)
    
    # If no credentials set yet, return a clean simulated sandbox payload
    if not token:
        return {
            "success": True,
            "simulated": True,
            "orderId": f"SANDBOX-DEMO-{order_id}",
            "amountUsd": usd_amount,
            "amountPkr": pkr_amount,
            "message": "PayPal Sandbox Credentials not yet configured in .env. Running in Demo Sandbox mode."
        }

    try:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        }
        payload = {
            "intent": "CAPTURE",
            "purchase_units": [
                {
                    "reference_id": f"smartdine_order_{order_id}",
                    "description": f"SmartDine Restaurant Dining Order #{order_id}",
                    "amount": {
                        "currency_code": "USD",
                        "value": f"{usd_amount:.2f}"
                    }
                }
            ],
            "application_context": {
                "brand_name": "SmartDine - The Royal Mughal Court",
                "landing_page": "NO_PREFERENCE",
                "user_action": "PAY_NOW",
                "shipping_preference": "NO_SHIPPING"
            }
        }
        res = requests.post(f"{BASE_URL}/v2/checkout/orders", json=payload, headers=headers, timeout=12)
        if res.ok:
            data = res.json()
            return {
                "success": True,
                "simulated": False,
                "orderId": data.get("id"),
                "status": data.get("status"),
                "amountUsd": usd_amount,
                "amountPkr": pkr_amount
            }
        else:
            print(f"PayPal Create Order Error: {res.text}")
            return {"success": False, "error": res.text}
    except Exception as e:
        return {"success": False, "error": str(e)}

def capture_paypal_order(paypal_order_id: str) -> Dict[str, Any]:
    """
    Captures payment for an approved PayPal order.
    """
    # If simulated
    if paypal_order_id.startswith("SANDBOX-DEMO-"):
        return {
            "success": True,
            "status": "COMPLETED",
            "captureId": f"CAP-{paypal_order_id}",
            "payerEmail": "demo-diner@sandbox.paypal.com",
            "simulated": True
        }

    token = get_paypal_access_token()
    if not token:
        return {"success": False, "error": "Missing PayPal credentials"}

    try:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        }
        res = requests.post(
            f"{BASE_URL}/v2/checkout/orders/{paypal_order_id}/capture",
            headers=headers,
            timeout=12
        )
        if res.ok:
            data = res.json()
            status = data.get("status")
            captures = data.get("purchase_units", [{}])[0].get("payments", {}).get("captures", [])
            capture_id = captures[0].get("id") if captures else paypal_order_id
            payer_email = data.get("payer", {}).get("email_address", "guest@sandbox.paypal.com")
            
            return {
                "success": True,
                "status": status,
                "captureId": capture_id,
                "payerEmail": payer_email,
                "simulated": False
            }
        else:
            return {"success": False, "error": res.text}
    except Exception as e:
        return {"success": False, "error": str(e)}

