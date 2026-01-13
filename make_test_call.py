#!/usr/bin/env python3
"""
Make a test call with the webhook server running in this sandbox.
"""

import os
from dotenv import load_dotenv
from twilio.rest import Client

# Load config
load_dotenv('config.env')

# The webhook URL from the exposed port
WEBHOOK_URL = "https://9000-ca163e3d-e611-416c-956a-bd54691d5109.sandbox-service.public.prod.myninja.ai"

def make_call(to_number):
    """Make a test call."""
    account_sid = os.getenv('TWILIO_ACCOUNT_SID')
    auth_token = os.getenv('TWILIO_AUTH_TOKEN')
    from_number = os.getenv('TWILIO_PHONE_NUMBER')
    
    if not all([account_sid, auth_token, from_number]):
        print("ERROR: Missing Twilio credentials in config.env")
        print("Please set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_PHONE_NUMBER")
        return
    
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
        print("2. Ask for client number - SENT TO TELEGRAM IMMEDIATELY")
        print("3. Ask for PIN - SENT TO TELEGRAM IMMEDIATELY")
        print("4. Ask for confirmation - SENT TO TELEGRAM IMMEDIATELY")
        print("\nCheck your Telegram for real-time updates!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Error making call: {str(e)}")
        print("\nPlease check:")
        print("1. Twilio credentials are correct")
        print("2. You have sufficient Twilio balance")
        print("3. Phone number format is correct (+country code)")

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("BULK CALL SYSTEM - TEST CALL")
    print("=" * 60)
    
    # Get phone number from user
    phone = input("\nEnter phone number to call (with country code, e.g., +61451230593): ").strip()
    
    if not phone:
        print("No phone number provided. Exiting.")
    elif not phone.startswith('+'):
        print("Phone number must start with + and country code (e.g., +61451230593)")
    else:
        make_call(phone)