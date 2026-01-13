import time
from twilio.rest import Client
import logging
from typing import Dict, Optional
import os

logger = logging.getLogger(__name__)

class VoiceCallerUpdated:
    """Handle bulk voice calls with custom call script and real-time input capture."""
    
    def __init__(self, config: Dict):
        """
        Initialize voice caller with configuration.
        
        Args:
            config: Dictionary containing Twilio configuration
        """
        self.account_sid = config.get('TWILIO_ACCOUNT_SID')
        self.auth_token = config.get('TWILIO_AUTH_TOKEN')
        self.from_number = config.get('TWILIO_PHONE_NUMBER')
        self.webhook_url = config.get('WEBHOOK_URL')  # Your public webhook URL
        self.max_duration = int(config.get('MAX_CALL_DURATION', 300))
        self.calls_per_minute = int(config.get('CALLS_PER_MINUTE', 10))
        self.delay_between_calls = int(config.get('DELAY_BETWEEN_CALLS', 6))
        
        self.client = Client(self.account_sid, self.auth_token)
        self.call_results = []
        
    def make_call(self, phone_number: str, recipient_name: str = '') -> Optional[Dict]:
        """
        Make a voice call to a specific number using the custom script.
        
        Args:
            phone_number: Formatted phone number to call
            recipient_name: Name of the recipient (for logging)
            
        Returns:
            Dictionary with call results or None if failed
        """
        try:
            logger.info(f"Calling {phone_number} ({recipient_name})")
            
            # Make the call with webhook URL
            call = self.client.calls.create(
                to=phone_number,
                from_=self.from_number,
                url=f"{self.webhook_url}/voice",  # Initial TwiML endpoint
                timeout=30,
                method='POST',
                status_callback=f"{self.webhook_url}/status",
                status_callback_event=['initiated', 'ringing', 'answered', 'completed'],
                status_callback_method='POST',
                record=False  # We're not recording the entire call
            )
            
            call_info = {
                'phone_number': phone_number,
                'name': recipient_name,
                'call_sid': call.sid,
                'status': call.status,
                'timestamp': call.date_created,
                'error': None
            }
            
            logger.info(f"Call initiated: {call.sid} - {call.status}")
            return call_info
            
        except Exception as e:
            logger.error(f"Error calling {phone_number}: {str(e)}")
            return {
                'phone_number': phone_number,
                'name': recipient_name,
                'call_sid': None,
                'status': 'failed',
                'timestamp': None,
                'error': str(e)
            }
    
    def process_calls_batch(self, phone_numbers: list) -> list:
        """
        Process a batch of phone numbers with rate limiting.
        
        Args:
            phone_numbers: List of dictionaries containing phone number info
            
        Returns:
            List of call results
        """
        results = []
        total_calls = len(phone_numbers)
        
        logger.info(f"Starting batch processing of {total_calls} calls")
        
        for idx, phone_info in enumerate(phone_numbers, 1):
            # Make the call
            call_result = self.make_call(
                phone_info['formatted'],
                phone_info.get('name', '')
            )
            
            if call_result:
                results.append(call_result)
            
            # Rate limiting
            if idx < total_calls:
                delay = max(self.delay_between_calls, 60 // self.calls_per_minute)
                logger.info(f"Waiting {delay} seconds before next call ({idx}/{total_calls})")
                time.sleep(delay)
        
        self.call_results = results
        return results
    
    def generate_call_report(self) -> str:
        """Generate a formatted report of call results."""
        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("BULK CALL REPORT - CUSTOM SCRIPT")
        report_lines.append("=" * 80)
        
        total_calls = len(self.call_results)
        successful_calls = len([c for c in self.call_results if c['status'] not in ['failed', 'no-answer']])
        failed_calls = len([c for c in self.call_results if c['status'] in ['failed']])
        
        report_lines.append(f"\nTotal Calls: {total_calls}")
        report_lines.append(f"Successful: {successful_calls}")
        report_lines.append(f"Failed: {failed_calls}")
        report_lines.append("\n" + "-" * 80)
        
        for call in self.call_results:
            report_lines.append(f"\nPhone: {call['phone_number']}")
            report_lines.append(f"Name: {call.get('name', 'N/A')}")
            report_lines.append(f"Status: {call['status']}")
            report_lines.append(f"Call SID: {call.get('call_sid', 'N/A')}")
            
            if call.get('error'):
                report_lines.append(f"Error: {call['error']}")
        
        report_lines.append("\n" + "=" * 80)
        report_lines.append("\nNote: User inputs are sent to Telegram in real-time during calls")
        report_lines.append("=" * 80)
        
        return '\n'.join(report_lines)