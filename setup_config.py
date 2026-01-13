#!/usr/bin/env python3
"""
Interactive setup script to configure the bulk call system.
"""

import os

def setup_config():
    """Interactive configuration setup."""
    print("=" * 70)
    print("BULK CALL SYSTEM - CONFIGURATION SETUP")
    print("=" * 70)
    print("\nThis script will help you set up your configuration file.")
    print("You'll need:")
    print("  1. Twilio Account SID and Auth Token")
    print("  2. Twilio Phone Number")
    print("  3. Telegram Bot Token")
    print("  4. Telegram Chat ID")
    print("\n" + "=" * 70)
    
    # Get Twilio credentials
    print("\n📞 TWILIO CONFIGURATION")
    print("-" * 70)
    print("Get these from: https://console.twilio.com/")
    
    twilio_sid = input("\nTwilio Account SID (starts with AC): ").strip()
    twilio_token = input("Twilio Auth Token: ").strip()
    twilio_phone = input("Twilio Phone Number (e.g., +15551234567): ").strip()
    
    # Get Telegram credentials
    print("\n💬 TELEGRAM CONFIGURATION")
    print("-" * 70)
    print("Bot Token: Get from @BotFather on Telegram")
    print("Chat ID: Send a message to your bot, then visit:")
    print("  https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates")
    
    telegram_token = input("\nTelegram Bot Token: ").strip()
    telegram_chat_id = input("Telegram Chat ID: ").strip()
    
    # Webhook URL
    webhook_url = "https://9000-ca163e3d-e611-416c-956a-bd54691d5109.sandbox-service.public.prod.myninja.ai"
    
    # Create config file
    config_content = f"""# Twilio Configuration
TWILIO_ACCOUNT_SID={twilio_sid}
TWILIO_AUTH_TOKEN={twilio_token}
TWILIO_PHONE_NUMBER={twilio_phone}

# Telegram Configuration
TELEGRAM_BOT_TOKEN={telegram_token}
TELEGRAM_CHAT_ID={telegram_chat_id}

# Webhook Configuration
WEBHOOK_URL={webhook_url}
WEBHOOK_PORT=9000

# Voice Call Settings
MAX_CALL_DURATION=300
RECORDING_MAX_DURATION=30

# Rate Limiting
CALLS_PER_MINUTE=10
DELAY_BETWEEN_CALLS=6

# Logging
LOG_LEVEL=INFO
"""
    
    # Write config file
    with open('config.env', 'w') as f:
        f.write(config_content)
    
    print("\n" + "=" * 70)
    print("✅ Configuration saved to config.env")
    print("=" * 70)
    
    # Validate
    print("\n🔍 VALIDATING CONFIGURATION...")
    print("-" * 70)
    
    issues = []
    
    if not twilio_sid.startswith('AC') or len(twilio_sid) != 34:
        issues.append("⚠️  Twilio Account SID format looks incorrect")
    
    if len(twilio_token) < 20:
        issues.append("⚠️  Twilio Auth Token looks too short")
    
    if not twilio_phone.startswith('+'):
        issues.append("⚠️  Twilio Phone Number should start with +")
    
    if ':' not in telegram_token:
        issues.append("⚠️  Telegram Bot Token format looks incorrect")
    
    if not telegram_chat_id:
        issues.append("⚠️  Telegram Chat ID is empty")
    
    if issues:
        print("\n⚠️  POTENTIAL ISSUES DETECTED:")
        for issue in issues:
            print(f"  {issue}")
        print("\nPlease double-check your credentials if calls don't work.")
    else:
        print("✅ All credentials look valid!")
    
    print("\n" + "=" * 70)
    print("NEXT STEPS:")
    print("=" * 70)
    print("1. Restart the webhook server:")
    print("   pkill -f webhook_server.py && python webhook_server.py &")
    print("\n2. Make a test call:")
    print("   python make_test_call.py")
    print("\n3. Check your Telegram for real-time messages!")
    print("=" * 70)

if __name__ == "__main__":
    try:
        setup_config()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled.")
    except Exception as e:
        print(f"\n\nError: {str(e)}")