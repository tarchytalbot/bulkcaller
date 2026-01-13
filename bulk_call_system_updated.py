#!/usr/bin/env python3
"""
Updated Bulk Call System with Real-time User Input Capture
Main orchestration script for automated voice calling with immediate Telegram delivery.
"""

import os
import logging
import argparse
from datetime import datetime
from dotenv import load_dotenv
import subprocess
import time
import signal
import sys

from csv_processor import CSVProcessor
from voice_caller_updated import VoiceCallerUpdated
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

# Global variable for webhook process
webhook_process = None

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
        'WEBHOOK_URL': os.getenv('WEBHOOK_URL'),
        'WEBHOOK_PORT': os.getenv('WEBHOOK_PORT', '5000'),
        'MAX_CALL_DURATION': os.getenv('MAX_CALL_DURATION', '300'),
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
        'TELEGRAM_CHAT_ID',
        'WEBHOOK_URL'
    ]
    
    missing_fields = [field for field in required_fields if not config.get(field)]
    
    if missing_fields:
        raise ValueError(f"Missing required configuration fields: {', '.join(missing_fields)}")
    
    return config

def start_webhook_server(port: str):
    """Start the webhook server in background."""
    global webhook_process
    
    logger.info(f"Starting webhook server on port {port}...")
    
    try:
        webhook_process = subprocess.Popen(
            ['python', 'webhook_server.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait a bit for server to start
        time.sleep(3)
        
        if webhook_process.poll() is None:
            logger.info("✓ Webhook server started successfully")
            return True
        else:
            logger.error("✗ Webhook server failed to start")
            return False
            
    except Exception as e:
        logger.error(f"Error starting webhook server: {str(e)}")
        return False

def stop_webhook_server():
    """Stop the webhook server."""
    global webhook_process
    
    if webhook_process:
        logger.info("Stopping webhook server...")
        webhook_process.terminate()
        try:
            webhook_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            webhook_process.kill()
        logger.info("Webhook server stopped")

def signal_handler(sig, frame):
    """Handle interrupt signals."""
    logger.info("\nReceived interrupt signal. Cleaning up...")
    stop_webhook_server()
    sys.exit(0)

def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(description='Updated Bulk Call System with Real-time Input Capture')
    parser.add_argument('--csv', required=True, help='Path to CSV file with phone numbers')
    parser.add_argument('--config', default='config.env', help='Path to configuration file')
    parser.add_argument('--phone-column', default='phone_number', help='Name of phone number column in CSV')
    parser.add_argument('--dry-run', action='store_true', help='Process CSV but don\'t make calls')
    parser.add_argument('--no-webhook', action='store_true', help='Don\'t start webhook server (use if already running)')
    
    args = parser.parse_args()
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Load configuration
        logger.info("Loading configuration...")
        config = load_config(args.config)
        logger.info("Configuration loaded successfully")
        
        # Start webhook server if not disabled
        if not args.no_webhook:
            if not start_webhook_server(config['WEBHOOK_PORT']):
                logger.error("Failed to start webhook server. Exiting.")
                return 1
            
            logger.info(f"Webhook server running at: {config['WEBHOOK_URL']}")
            logger.info("User inputs will be sent to Telegram in real-time")
        
        # Initialize CSV processor
        logger.info("Processing CSV file...")
        csv_processor = CSVProcessor(args.csv, args.phone_column)
        
        if not csv_processor.load_csv():
            logger.error("Failed to load CSV file")
            stop_webhook_server()
            return 1
        
        valid_numbers, invalid_numbers = csv_processor.process_numbers()
        
        logger.info(f"Found {len(valid_numbers)} valid phone numbers")
        logger.info(f"Found {len(invalid_numbers)} invalid phone numbers")
        
        # Export processing results
        csv_processor.export_results('call_results.csv')
        
        if args.dry_run:
            logger.info("Dry run complete. No calls made.")
            stop_webhook_server()
            return 0
        
        if not valid_numbers:
            logger.warning("No valid phone numbers to call")
            stop_webhook_server()
            return 1
        
        # Send initial notification to Telegram
        telegram_sender = TelegramSender(
            config['TELEGRAM_BOT_TOKEN'],
            config['TELEGRAM_CHAT_ID']
        )
        
        start_notification = f"🚀 <b>Bulk Call Campaign Started</b>\n\n"
        start_notification += f"📊 Total numbers: {len(valid_numbers)}\n"
        start_notification += f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        start_notification += f"💬 User inputs will be sent here in real-time as calls progress."
        
        telegram_sender.send_message(start_notification)
        
        # Initialize voice caller
        logger.info("Initializing voice caller...")
        voice_caller = VoiceCallerUpdated(config)
        
        # Process calls
        logger.info("Starting bulk calling process...")
        logger.info("=" * 80)
        logger.info("IMPORTANT: User inputs will be sent to Telegram immediately")
        logger.info("Monitor your Telegram for real-time updates")
        logger.info("=" * 80)
        
        call_results = voice_caller.process_calls_batch(valid_numbers)
        
        # Generate and save call report
        report = voice_caller.generate_call_report()
        
        report_filename = f"call_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(report_filename, 'w') as f:
            f.write(report)
        
        logger.info(f"Call report saved to {report_filename}")
        
        # Send completion notification to Telegram
        completion_notification = f"✅ <b>Bulk Call Campaign Complete</b>\n\n"
        completion_notification += f"📊 Total calls: {len(call_results)}\n"
        completion_notification += f"✓ Successful: {len([c for c in call_results if c['status'] not in ['failed', 'no-answer']])}\n"
        completion_notification += f"✗ Failed: {len([c for c in call_results if c['status'] in ['failed']])}\n\n"
        completion_notification += f"⏰ Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        completion_notification += f"📄 Report: {report_filename}"
        
        telegram_sender.send_message(completion_notification)
        
        logger.info("Bulk call system completed successfully")
        
        # Stop webhook server
        if not args.no_webhook:
            stop_webhook_server()
        
        return 0
        
    except Exception as e:
        logger.error(f"Error in bulk call system: {str(e)}")
        stop_webhook_server()
        return 1

if __name__ == "__main__":
    exit(main())