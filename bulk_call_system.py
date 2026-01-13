#!/usr/bin/env python3
"""
Bulk Call System with Telegram Integration
Main orchestration script for automated voice calling and recording distribution.
"""

import os
import logging
import argparse
from datetime import datetime
from dotenv import load_dotenv

from csv_processor import CSVProcessor
from voice_caller import VoiceCaller
from telegram_sender import TelegramSender

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'bulk_call_system_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def load_config(config_path: str = 'config.env') -> dict:
    """
    Load configuration from environment file.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Dictionary with configuration values
    """
    load_dotenv(config_path)
    
    config = {
        'TWILIO_ACCOUNT_SID': os.getenv('TWILIO_ACCOUNT_SID'),
        'TWILIO_AUTH_TOKEN': os.getenv('TWILIO_AUTH_TOKEN'),
        'TWILIO_PHONE_NUMBER': os.getenv('TWILIO_PHONE_NUMBER'),
        'TELEGRAM_BOT_TOKEN': os.getenv('TELEGRAM_BOT_TOKEN'),
        'TELEGRAM_CHAT_ID': os.getenv('TELEGRAM_CHAT_ID'),
        'CALL_MESSAGE_URL': os.getenv('CALL_MESSAGE_URL'),
        'MAX_CALL_DURATION': os.getenv('MAX_CALL_DURATION', '60'),
        'RECORDING_MAX_DURATION': os.getenv('RECORDING_MAX_DURATION', '30'),
        'CALLS_PER_MINUTE': os.getenv('CALLS_PER_MINUTE', '10'),
        'DELAY_BETWEEN_CALLS': os.getenv('DELAY_BETWEEN_CALLS', '6'),
        'LOG_LEVEL': os.getenv('LOG_LEVEL', 'INFO')
    }
    
    # Validate required configuration
    required_fields = [
        'TWILIO_ACCOUNT_SID',
        'TWILIO_AUTH_TOKEN',
        'TWILIO_PHONE_NUMBER',
        'TELEGRAM_BOT_TOKEN',
        'TELEGRAM_CHAT_ID'
    ]
    
    missing_fields = [field for field in required_fields if not config.get(field)]
    
    if missing_fields:
        raise ValueError(f"Missing required configuration fields: {', '.join(missing_fields)}")
    
    return config

def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(description='Bulk Call System with Telegram Integration')
    parser.add_argument('--csv', required=True, help='Path to CSV file with phone numbers')
    parser.add_argument('--config', default='config.env', help='Path to configuration file')
    parser.add_argument('--phone-column', default='phone_number', help='Name of phone number column in CSV')
    parser.add_argument('--test-mode', action='store_true', help='Run in test mode (no actual calls)')
    parser.add_argument('--send-to-telegram', action='store_true', help='Send results to Telegram')
    parser.add_argument('--dry-run', action='store_true', help='Process CSV but don\'t make calls')
    
    args = parser.parse_args()
    
    try:
        # Load configuration
        logger.info("Loading configuration...")
        config = load_config(args.config)
        logger.info("Configuration loaded successfully")
        
        # Initialize CSV processor
        logger.info("Processing CSV file...")
        csv_processor = CSVProcessor(args.csv, args.phone_column)
        
        if not csv_processor.load_csv():
            logger.error("Failed to load CSV file")
            return 1
        
        valid_numbers, invalid_numbers = csv_processor.process_numbers()
        
        logger.info(f"Found {len(valid_numbers)} valid phone numbers")
        logger.info(f"Found {len(invalid_numbers)} invalid phone numbers")
        
        # Export processing results
        csv_processor.export_results('call_results.csv')
        
        if args.dry_run:
            logger.info("Dry run complete. No calls made.")
            return 0
        
        if not valid_numbers:
            logger.warning("No valid phone numbers to call")
            return 1
        
        # Initialize voice caller
        logger.info("Initializing voice caller...")
        voice_caller = VoiceCaller(config)
        
        # Process calls
        logger.info("Starting bulk calling process...")
        call_results = voice_caller.process_calls_batch(valid_numbers)
        
        # Generate and save call report
        report = voice_caller.generate_call_report()
        
        report_filename = f"call_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(report_filename, 'w') as f:
            f.write(report)
        
        logger.info(f"Call report saved to {report_filename}")
        
        # Send to Telegram if requested
        if args.send_to_telegram:
            logger.info("Sending results to Telegram...")
            
            telegram_sender = TelegramSender(
                config['TELEGRAM_BOT_TOKEN'],
                config['TELEGRAM_CHAT_ID']
            )
            
            # Send notification that process is complete
            notification = f"🚀 <b>Bulk Call Process Complete</b>\n\n"
            notification += f"• Total calls: {len(call_results)}\n"
            notification += f"• Successful: {len([c for c in call_results if c['status'] not in ['failed', 'no-answer']])}\n"
            notification += f"• Failed: {len([c for c in call_results if c['status'] in ['failed']])}\n\n"
            notification += f"Report file: {report_filename}"
            
            telegram_sender.send_message(notification)
            
            # Send detailed report
            telegram_sender.send_recording_report(call_results)
            
            logger.info("Results sent to Telegram successfully")
        
        logger.info("Bulk call system completed successfully")
        return 0
        
    except Exception as e:
        logger.error(f"Error in bulk call system: {str(e)}")
        return 1

if __name__ == "__main__":
    exit(main())