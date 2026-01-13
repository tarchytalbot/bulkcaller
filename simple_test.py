#!/usr/bin/env python3
"""
Simple test to make a call with the webhook server running in this sandbox.
"""

import os
from dotenv import load_dotenv
from twilio.rest import Client

load_dotenv('config.env')

# Get the exposed port URL
# You need to expose port 5000 first using the expose-port tool
WEBHOOK_BASE_URL = "https://9000-c4dd064f-6eb8-4d89-8341-367d7bb383c1.sandbox-service.public.prod.myninja.ai"

def make_test_call(to_number):
    """Make a test call."""
    account_sid = os.getenv('TWILIO_ACCOUNT_SID')
    auth_token = os.getenv('TWILIO_AUTH_TOKEN')
    from_number = os.getenv('TWILIO_PHONE_NUMBER')
    
    client = Client(account_sid, auth_token)
    
    print(f"Making call to {to_number}")
    print(f"Webhook URL: {WEBHOOK_BASE_URL}/voice")
    
    call = client.calls.create(
        to=to_number,
        from_=from_number,
        url=f"{WEBHOOK_BASE_URL}/voice",
        method='POST',
        status_callback=f"{WEBHOOK_BASE_URL}/status",
        status_callback_event=['initiated', 'ringing', 'answered', 'completed'],
        status_callback_method='POST'
    )
    
    print(f"Call initiated: {call.sid}")
    print(f"Status: {call.status}")
    
    return call.sid

if __name__ == "__main__":
    # Test with your number
    test_number = input("Enter phone number to call (with country code, e.g., +61451230593): ")
    make_test_call(test_number)