#!/usr/bin/env python3
"""
Make a test call - non-interactive version.
Usage: python test_call.py +61451230593
"""

import os
import sys
from dotenv import load_dotenv
from twilio.rest import Client

# Load config
load_dotenv('config.env')

# The webhook URL from the exposed port
WEBHOOK_URL = "http://3.24.166.125:9000"

def make_call(to_number):
    """Make a test call."""
    account_sid = os.getenv('TWILIO_ACCOUNT_SID')
    auth_token = os.getenv('TWILIO_AUTH_TOKEN')
    from_number = os.getenv('TWILIO_PHONE_NUMBER')
    
    if not all([account_sid, auth_token, from_number]):
        print("ERROR: Missing Twilio credentials in config.env")
        print("Please set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_PHONE_NUMBER")
        return False
    
    client = Client(account_sid, auth_token)
    
    print("=" * 60)
    print("MAKING TEST CALL")
    print("=" * 60)
    print(f"To: {to_number}")
    print(f"From: {from_number}")
    print(f"Webhook: {WEBHOOK_URL}/voice")
    print("=" * 60)
    
    try:
        call = client.calls.create(
            to=to_number,
            from_=from_number,
            url=f"{WEBHOOK_URL}/voice",
            method='POST',
            status_callback=f"{WEBHOOK_URL}/status",
            status_callback_event=['initiated', 'ringing', 'answered', 'completed'],
            status_callback_method='POST'
        )
        
        print(f"\n✓ Call initiated successfully!")
        print(f"Call SID: {call.sid}")
        print(f"Status: {call.status}")
        print(f"\nThe call will:")
        print("1. Play the automated ING Bank message")
        print("2. Ask for client number - will be logged to server")
        print("3. Ask for PIN - will be logged to server")
        print("4. Ask for confirmation - will be logged to server")
        print("\nTo see the captured inputs, check the webhook server logs:")
        print("  tail -f /workspace/outputs/workspace_output_*.txt")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n✗ Error making call: {str(e)}")
        print("\nPlease check:")
        print("1. Twilio credentials are correct")
        print("2. You have sufficient Twilio balance")
        print("3. Phone number format is correct (+country code)")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_call.py +61451230593")
        print("Example: python test_call.py +61451230593")
        sys.exit(1)
    
    phone = sys.argv[1].strip()
    
    if not phone.startswith('+'):
        print("Phone number must start with + and country code (e.g., +61451230593)")
        sys.exit(1)
    
    success = make_call(phone)
    sys.exit(0 if success else 1)