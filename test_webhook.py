#!/usr/bin/env python3
"""
Test script to verify webhook server is working correctly.
"""

import requests
import json
import time
from dotenv import load_dotenv
import os

load_dotenv('config.env')

def test_health_endpoint(base_url):
    """Test the health check endpoint."""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✓ Health check passed")
            print(f"  Response: {response.json()}")
            return True
        else:
            print(f"✗ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Health check error: {str(e)}")
        return False

def test_voice_endpoint(base_url):
    """Test the voice endpoint."""
    print("\nTesting voice endpoint...")
    try:
        # Simulate Twilio request
        data = {
            'CallSid': 'CA_test_12345',
            'From': '+15551234567',
            'To': '+15559876543'
        }
        
        response = requests.post(f"{base_url}/voice", data=data)
        if response.status_code == 200:
            print("✓ Voice endpoint responding")
            print(f"  Content-Type: {response.headers.get('Content-Type')}")
            print(f"  Response length: {len(response.text)} bytes")
            return True
        else:
            print(f"✗ Voice endpoint failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Voice endpoint error: {str(e)}")
        return False

def test_client_number_endpoint(base_url):
    """Test the client number handling endpoint."""
    print("\nTesting client number endpoint...")
    try:
        # Simulate Twilio request with user input
        data = {
            'CallSid': 'CA_test_12345',
            'From': '+15551234567',
            'Digits': '987654321'
        }
        
        response = requests.post(f"{base_url}/handle_client_number", data=data)
        if response.status_code == 200:
            print("✓ Client number endpoint responding")
            print("  Note: Check your Telegram for test message!")
            return True
        else:
            print(f"✗ Client number endpoint failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Client number endpoint error: {str(e)}")
        return False

def test_telegram_connection():
    """Test Telegram bot connection."""
    print("\nTesting Telegram connection...")
    try:
        bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        chat_id = os.getenv('TELEGRAM_CHAT_ID')
        
        if not bot_token or not chat_id:
            print("✗ Telegram credentials not configured")
            return False
        
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        data = {
            'chat_id': chat_id,
            'text': '🧪 Webhook Test - Telegram connection successful!'
        }
        
        response = requests.post(url, json=data)
        if response.status_code == 200:
            print("✓ Telegram connection successful")
            print("  Check your Telegram for test message!")
            return True
        else:
            print(f"✗ Telegram connection failed: {response.status_code}")
            print(f"  Response: {response.text}")
            return False
    except Exception as e:
        print(f"✗ Telegram connection error: {str(e)}")
        return False

def main():
    """Run all tests."""
    print("=" * 60)
    print("WEBHOOK SERVER TEST SUITE")
    print("=" * 60)
    
    # Get webhook URL from config
    webhook_url = os.getenv('WEBHOOK_URL')
    
    if not webhook_url:
        print("\n✗ WEBHOOK_URL not configured in config.env")
        print("  Please set WEBHOOK_URL before running tests")
        return
    
    print(f"\nTesting webhook at: {webhook_url}")
    print("-" * 60)
    
    results = []
    
    # Run tests
    results.append(("Health Check", test_health_endpoint(webhook_url)))
    results.append(("Voice Endpoint", test_voice_endpoint(webhook_url)))
    results.append(("Telegram Connection", test_telegram_connection()))
    results.append(("Client Number Endpoint", test_client_number_endpoint(webhook_url)))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    print("-" * 60)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✓ All tests passed! Webhook server is ready.")
    else:
        print("\n✗ Some tests failed. Please check the errors above.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()