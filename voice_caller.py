import time
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse, Gather, Say, Record
import logging
from typing import Dict, Optional
import os

logger = logging.getLogger(__name__)

class VoiceCaller:
    """Handle bulk voice calls with message playback and user input recording."""
    
    def __init__(self, config: Dict):
        """
        Initialize voice caller with configuration.
        
        Args:
            config: Dictionary containing Twilio configuration
        """
        self.account_sid = config.get('TWILIO_ACCOUNT_SID')
        self.auth_token = config.get('TWILIO_AUTH_TOKEN')
        self.from_number = config.get('TWILIO_PHONE_NUMBER')
        self.message_url = config.get('CALL_MESSAGE_URL')
        self.max_duration = int(config.get('MAX_CALL_DURATION', 60))
        self.recording_max_duration = int(config.get('RECORDING_MAX_DURATION', 30))
        self.calls_per_minute = int(config.get('CALLS_PER_MINUTE', 10))
        self.delay_between_calls = int(config.get('DELAY_BETWEEN_CALLS', 6))
        
        self.client = Client(self.account_sid, self.auth_token)
        self.call_results = []
        
    def generate_twiml_url(self, action_url: str) -> str:
        """
        Generate TwiML URL for call handling.
        This creates a URL that Twilio will fetch to get call instructions.
        
        Args:
            action_url: URL where recording results will be sent
            
        Returns:
            TwiML URL or TwiML string
        """
        # Create TwiML instructions
        response = VoiceResponse()
        
        # Play pre-set message
        if self.message_url:
            response.play(self.message_url)
        else:
            response.say("Hello, please listen to the following message and then press any key to record your response.")
        
        # Gather user input (DTMF)
        gather = Gather(
            num_digits=1,
            action=action_url,
            method='POST',
            timeout=10
        )
        gather.say("Press any key to record your message, or stay on the line to disconnect.")
        response.append(gather)
        
        # If no input, hang up
        response.say("No input received. Goodbye.")
        response.hangup()
        
        return str(response)
    
    def make_call(self, phone_number: str, recipient_name: str = '') -> Optional[Dict]:
        """
        Make a voice call to a specific number.
        
        Args:
            phone_number: Formatted phone number to call
            recipient_name: Name of the recipient (for logging)
            
        Returns:
            Dictionary with call results or None if failed
        """
        try:
            # In a real implementation, you would host this TwiML on a server
            # For now, we'll use a simple approach
            twiml_url = self.generate_twiml_url(action_url="http://example.com/recording")
            
            logger.info(f"Calling {phone_number} ({recipient_name})")
            
            # Make the call
            call = self.client.calls.create(
                to=phone_number,
                from_=self.from_number,
                url=twiml_url,
                timeout=30,
                method='GET',
                status_callback=f"http://example.com/status",
                status_callback_event=['initiated', 'ringing', 'answered', 'completed'],
                status_callback_method='POST',
                record=True
            )
            
            call_info = {
                'phone_number': phone_number,
                'name': recipient_name,
                'call_sid': call.sid,
                'status': call.status,
                'timestamp': call.date_created,
                'recording_url': None,
                'dtmf_input': None,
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
                'recording_url': None,
                'dtmf_input': None,
                'error': str(e)
            }
    
    def get_recording(self, call_sid: str) -> Optional[str]:
        """
        Retrieve recording URL for a call.
        
        Args:
            call_sid: Call SID from Twilio
            
        Returns:
            Recording URL or None if not available
        """
        try:
            call = self.client.calls(call_sid).fetch()
            
            if call and hasattr(call, 'subresource_uris'):
                recordings_uri = call.subresource_uris.get('recordings')
                
                if recordings_uri:
                    recordings = self.client.recordings.list(call_sid=call_sid, limit=1)
                    
                    if recordings:
                        recording = recordings[0]
                        return f"https://api.twilio.com{recording.uri}.mp3"
            
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving recording for {call_sid}: {str(e)}")
            return None
    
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
                
                # Get recording after a short delay
                if call_result.get('call_sid'):
                    time.sleep(5)  # Wait for call to potentially connect
                    recording_url = self.get_recording(call_result['call_sid'])
                    call_result['recording_url'] = recording_url
            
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
        report_lines.append("BULK CALL REPORT")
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
            report_lines.append(f"Recording: {call.get('recording_url', 'No recording')}")
            
            if call.get('error'):
                report_lines.append(f"Error: {call['error']}")
        
        report_lines.append("\n" + "=" * 80)
        
        return '\n'.join(report_lines)