import requests
import logging
from typing import Optional, List
import os

logger = logging.getLogger(__name__)

class TelegramSender:
    """Handle sending recordings and reports to Telegram."""
    
    def __init__(self, bot_token: str, chat_id: str):
        """
        Initialize Telegram sender.
        
        Args:
            bot_token: Telegram bot token
            chat_id: Telegram chat ID to send messages to
        """
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
        
    def send_message(self, message: str) -> bool:
        """
        Send text message to Telegram.
        
        Args:
            message: Text message to send
            
        Returns:
            True if successful, False otherwise
        """
        try:
            url = f"{self.base_url}/sendMessage"
            payload = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            
            logger.info(f"Message sent to Telegram successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error sending message to Telegram: {str(e)}")
            return False
    
    def send_audio_file(self, file_path: str, caption: str = "") -> bool:
        """
        Send audio file to Telegram.
        
        Args:
            file_path: Path to audio file
            caption: Optional caption for the file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not os.path.exists(file_path):
                logger.error(f"Audio file not found: {file_path}")
                return False
            
            url = f"{self.base_url}/sendAudio"
            
            with open(file_path, 'rb') as audio_file:
                files = {
                    'audio': audio_file
                }
                data = {
                    'chat_id': self.chat_id,
                    'caption': caption
                }
                
                response = requests.post(url, files=files, data=data, timeout=60)
                response.raise_for_status()
            
            logger.info(f"Audio file sent to Telegram successfully: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending audio file to Telegram: {str(e)}")
            return False
    
    def send_audio_from_url(self, audio_url: str, caption: str = "") -> bool:
        """
        Send audio from URL to Telegram.
        
        Args:
            audio_url: URL of audio file
            caption: Optional caption for the file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            url = f"{self.base_url}/sendAudio"
            payload = {
                'chat_id': self.chat_id,
                'audio': audio_url,
                'caption': caption
            }
            
            response = requests.post(url, json=payload, timeout=60)
            response.raise_for_status()
            
            logger.info(f"Audio sent to Telegram successfully: {audio_url}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending audio from URL to Telegram: {str(e)}")
            return False
    
    def send_recording_report(self, call_results: List[dict]) -> bool:
        """
        Send formatted report of call recordings to Telegram.
        
        Args:
            call_results: List of call result dictionaries
            
        Returns:
            True if successful, False otherwise
        """
        message = "📞 <b>BULK CALL RESULTS REPORT</b>\n\n"
        
        total_calls = len(call_results)
        successful_calls = len([c for c in call_results if c['status'] not in ['failed', 'no-answer']])
        failed_calls = len([c for c in call_results if c['status'] in ['failed']])
        
        message += f"📊 <b>Summary:</b>\n"
        message += f"• Total Calls: {total_calls}\n"
        message += f"• Successful: {successful_calls}\n"
        message += f"• Failed: {failed_calls}\n\n"
        
        message += "📋 <b>Details:</b>\n"
        
        for idx, call in enumerate(call_results, 1):
            status_emoji = "✅" if call['status'] not in ['failed', 'no-answer'] else "❌"
            message += f"\n{status_emoji} <b>Call {idx}:</b>\n"
            message += f"• Phone: {call['phone_number']}\n"
            message += f"• Name: {call.get('name', 'N/A')}\n"
            message += f"• Status: {call['status']}\n"
            
            if call.get('recording_url'):
                message += f"• Recording: Available\n"
                # Send the actual audio file if URL is available
                if call.get('recording_url').startswith('http'):
                    self.send_audio_from_url(call['recording_url'], f"Recording from {call['phone_number']}")
            else:
                message += f"• Recording: Not available\n"
            
            if call.get('error'):
                message += f"• Error: {call['error']}\n"
        
        return self.send_message(message)
    
    def send_batch_recording_summary(self, call_results: List[dict]) -> bool:
        """
        Send a summary message with links to all recordings.
        
        Args:
            call_results: List of call result dictionaries
            
        Returns:
            True if successful, False otherwise
        """
        message = "🎙️ <b>RECORDING SUMMARY</b>\n\n"
        message += f"Total recordings available: {len([c for c in call_results if c.get('recording_url')])}\n\n"
        
        for idx, call in enumerate(call_results, 1):
            if call.get('recording_url'):
                name = call.get('name', f"Contact {idx}")
                message += f"{idx}. <b>{name}</b> ({call['phone_number']})\n"
                message += f"   Recording: {call['recording_url']}\n\n"
        
        if len([c for c in call_results if c.get('recording_url')]) == 0:
            message += "No recordings available."
        
        return self.send_message(message)