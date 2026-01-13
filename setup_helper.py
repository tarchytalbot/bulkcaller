#!/usr/bin/env python3
"""
Setup Helper Script for Bulk Call System
Helps users configure the system and test their setup.
"""

import os
import sys
import re
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class SetupHelper:
    """Helper class for system setup and configuration."""
    
    def __init__(self):
        self.config_file = "config.env"
        self.required_fields = [
            'TWILIO_ACCOUNT_SID',
            'TWILIO_AUTH_TOKEN', 
            'TWILIO_PHONE_NUMBER',
            'TELEGRAM_BOT_TOKEN',
            'TELEGRAM_CHAT_ID'
        ]
    
    def check_files(self):
        """Check if all required files exist."""
        logger.info("Checking required files...")
        
        required_files = [
            'bulk_call_system.py',
            'csv_processor.py',
            'voice_caller.py',
            'telegram_sender.py',
            'requirements.txt'
        ]
        
        missing_files = []
        for file in required_files:
            if not os.path.exists(file):
                missing_files.append(file)
                logger.warning(f"Missing: {file}")
            else:
                logger.info(f"✓ Found: {file}")
        
        if missing_files:
            logger.error(f"Missing {len(missing_files)} required files")
            return False
        
        logger.info("All required files found!")
        return True
    
    def check_dependencies(self):
        """Check if Python dependencies are installed."""
        logger.info("\nChecking Python dependencies...")
        
        try:
            import twilio
            logger.info("✓ twilio installed")
        except ImportError:
            logger.warning("✗ twilio not installed")
            return False
        
        try:
            import telegram
            logger.info("✓ python-telegram-bot installed")
        except ImportError:
            logger.warning("✗ python-telegram-bot not installed")
            return False
        
        try:
            import dotenv
            logger.info("✓ python-dotenv installed")
        except ImportError:
            logger.warning("✗ python-dotenv not installed")
            return False
        
        try:
            import pandas
            logger.info("✓ pandas installed")
        except ImportError:
            logger.warning("✗ pandas not installed")
            return False
        
        logger.info("All dependencies installed!")
        return True
    
    def validate_twilio_account_sid(self, sid):
        """Validate Twilio Account SID format."""
        return re.match(r'^AC[a-f0-9]{32}$', sid) is not None
    
    def validate_twilio_phone_number(self, phone):
        """Validate Twilio phone number format."""
        return re.match(r'^\+?[1-9]\d{1,14}$', phone) is not None
    
    def validate_telegram_bot_token(self, token):
        """Validate Telegram bot token format."""
        return re.match(r'^\d+:[A-Za-z0-9_-]{35}$', token) is not None
    
    def validate_config(self):
        """Validate configuration file."""
        logger.info("\nValidating configuration...")
        
        if not os.path.exists(self.config_file):
            logger.error(f"Configuration file '{self.config_file}' not found")
            logger.info("Please copy 'config.env.template' to 'config.env' and fill in your credentials")
            return False
        
        # Load and validate configuration
        from dotenv import load_dotenv
        load_dotenv(self.config_file)
        
        issues = []
        
        # Check Twilio Account SID
        account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        if not account_sid:
            issues.append("TWILIO_ACCOUNT_SID not set")
        elif not self.validate_twilio_account_sid(account_sid):
            issues.append("TWILIO_ACCOUNT_SID format invalid (should be like ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxx)")
        
        # Check Twilio Auth Token
        auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        if not auth_token:
            issues.append("TWILIO_AUTH_TOKEN not set")
        elif len(auth_token) < 10:
            issues.append("TWILIO_AUTH_TOKEN appears too short")
        
        # Check Twilio Phone Number
        phone_number = os.getenv('TWILIO_PHONE_NUMBER')
        if not phone_number:
            issues.append("TWILIO_PHONE_NUMBER not set")
        elif not self.validate_twilio_phone_number(phone_number):
            issues.append("TWILIO_PHONE_NUMBER format invalid (should be like +15551234567)")
        
        # Check Telegram Bot Token
        bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        if not bot_token:
            issues.append("TELEGRAM_BOT_TOKEN not set")
        elif not self.validate_telegram_bot_token(bot_token):
            issues.append("TELEGRAM_BOT_TOKEN format invalid")
        
        # Check Telegram Chat ID
        chat_id = os.getenv('TELEGRAM_CHAT_ID')
        if not chat_id:
            issues.append("TELEGRAM_CHAT_ID not set")
        
        if issues:
            logger.error("\nConfiguration issues found:")
            for issue in issues:
                logger.error(f"  ✗ {issue}")
            return False
        else:
            logger.info("✓ All configuration values are valid!")
            return True
    
    def test_twilio_connection(self):
        """Test Twilio API connection."""
        logger.info("\nTesting Twilio connection...")
        
        try:
            from dotenv import load_dotenv
            from twilio.rest import Client
            
            load_dotenv(self.config_file)
            
            account_sid = os.getenv('TWILIO_ACCOUNT_SID')
            auth_token = os.getenv('TWILIO_AUTH_TOKEN')
            
            client = Client(account_sid, auth_token)
            
            # Try to get account info
            account = client.api.accounts(account_sid).fetch()
            
            logger.info(f"✓ Twilio connection successful!")
            logger.info(f"  Account: {account.friendly_name}")
            logger.info(f"  Status: {account.status}")
            return True
            
        except Exception as e:
            logger.error(f"✗ Twilio connection failed: {str(e)}")
            return False
    
    def test_telegram_connection(self):
        """Test Telegram bot connection."""
        logger.info("\nTesting Telegram connection...")
        
        try:
            from dotenv import load_dotenv
            import requests
            
            load_dotenv(self.config_file)
            
            bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
            chat_id = os.getenv('TELEGRAM_CHAT_ID')
            
            # Test bot info
            url = f"https://api.telegram.org/bot{bot_token}/getMe"
            response = requests.get(url)
            
            if response.status_code == 200:
                bot_info = response.json()['result']
                logger.info(f"✓ Telegram bot connection successful!")
                logger.info(f"  Bot name: @{bot_info['username']}")
                
                # Test sending a message
                message_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
                message_response = requests.post(message_url, json={
                    'chat_id': chat_id,
                    'text': '✅ Bulk Call System setup test successful!'
                })
                
                if message_response.status_code == 200:
                    logger.info(f"✓ Test message sent to Telegram!")
                    return True
                else:
                    logger.error(f"✗ Failed to send test message: {message_response.text}")
                    return False
            else:
                logger.error(f"✗ Telegram bot connection failed: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"✗ Telegram connection failed: {str(e)}")
            return False
    
    def validate_csv_format(self, csv_path):
        """Validate CSV file format."""
        logger.info(f"\nValidating CSV file: {csv_path}")
        
        if not os.path.exists(csv_path):
            logger.error(f"CSV file not found: {csv_path}")
            return False
        
        try:
            import pandas as pd
            df = pd.read_csv(csv_path)
            
            logger.info(f"✓ CSV file loaded successfully")
            logger.info(f"  Rows: {len(df)}")
            logger.info(f"  Columns: {', '.join(df.columns)}")
            
            # Check for phone-like columns
            phone_columns = []
            for col in df.columns:
                if 'phone' in col.lower() or 'number' in col.lower() or 'contact' in col.lower():
                    phone_columns.append(col)
            
            if phone_columns:
                logger.info(f"  Likely phone columns: {', '.join(phone_columns)}")
            else:
                logger.warning("  No obvious phone number columns found")
                logger.info(f"  Available columns: {', '.join(df.columns)}")
            
            return True
            
        except Exception as e:
            logger.error(f"✗ CSV validation failed: {str(e)}")
            return False
    
    def generate_config_template(self):
        """Generate a configuration template."""
        logger.info("\nGenerating configuration template...")
        
        template = """# Twilio Configuration
TWILIO_ACCOUNT_SID=your_account_sid_here
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890

# Telegram Configuration
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here

# Voice Call Settings
CALL_MESSAGE_URL=https://your-domain.com/message.mp3
MAX_CALL_DURATION=60
RECORDING_MAX_DURATION=30

# Rate Limiting
CALLS_PER_MINUTE=10
DELAY_BETWEEN_CALLS=6

# Logging
LOG_LEVEL=INFO
"""
        
        with open('config.env.template', 'w') as f:
            f.write(template)
        
        logger.info("✓ Configuration template generated: config.env.template")
        return True
    
    def run_setup_check(self, csv_file=None):
        """Run complete setup check."""
        logger.info("=" * 60)
        logger.info("BULK CALL SYSTEM SETUP CHECK")
        logger.info("=" * 60)
        
        all_passed = True
        
        # Check files
        if not self.check_files():
            all_passed = False
        
        # Check dependencies
        if not self.check_dependencies():
            logger.error("Please install dependencies: pip install -r requirements.txt")
            all_passed = False
        
        # Validate configuration
        if not self.validate_config():
            all_passed = False
        
        # Test connections if config is valid
        if all_passed:
            if not self.test_twilio_connection():
                logger.warning("Twilio connection failed - check your credentials")
            
            if not self.test_telegram_connection():
                logger.warning("Telegram connection failed - check your credentials")
        
        # Validate CSV if provided
        if csv_file:
            self.validate_csv_format(csv_file)
        
        # Final summary
        logger.info("\n" + "=" * 60)
        if all_passed:
            logger.info("✓ SETUP CHECK PASSED - System is ready!")
            logger.info("=" * 60)
            logger.info("\nNext steps:")
            logger.info("1. Prepare your CSV file with phone numbers")
            logger.info("2. Run: python bulk_call_system.py --csv your_file.csv --dry-run")
            logger.info("3. If dry run succeeds, run without --dry-run to make actual calls")
        else:
            logger.info("✗ SETUP CHECK FAILED - Please fix the issues above")
            logger.info("=" * 60)
        
        return all_passed

def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Setup Helper for Bulk Call System')
    parser.add_argument('--generate-template', action='store_true', 
                       help='Generate configuration template')
    parser.add_argument('--csv', help='Validate a specific CSV file')
    
    args = parser.parse_args()
    
    helper = SetupHelper()
    
    if args.generate_template:
        helper.generate_config_template()
    else:
        helper.run_setup_check(csv_file=args.csv)

if __name__ == "__main__":
    main()