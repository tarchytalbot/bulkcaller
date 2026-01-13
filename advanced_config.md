# Advanced Configuration Guide

This guide covers advanced configuration options and customization for the Bulk Call System.

## Twilio Configuration

### Voice Call Settings

```bash
# Maximum call duration in seconds
MAX_CALL_DURATION=60

# Maximum recording duration in seconds  
RECORDING_MAX_DURATION=30

# Pre-recorded message URL (must be publicly accessible)
CALL_MESSAGE_URL=https://your-domain.com/message.mp3
```

### Rate Limiting

```bash
# Calls per minute (adjust based on your Twilio plan)
CALLS_PER_MINUTE=10

# Delay between calls in seconds (automatic calculation)
DELAY_BETWEEN_CALLS=6
```

**Recommended Rate Limits:**
- Free Trial: 1-2 calls per minute
- Standard: 10-20 calls per minute
- Enterprise: 50+ calls per minute

### Advanced TwiML Options

The system generates TwiML dynamically. You can customize the call flow by modifying `voice_caller.py`:

```python
# In VoiceCaller.generate_twiml_url()

response = VoiceResponse()

# Play audio message
response.play(self.message_url)

# Gather DTMF input
gather = Gather(
    num_digits=1,  # Number of digits to collect
    action=action_url,
    method='POST',
    timeout=10,  # Wait time for input
    finish_on_key='#'  # Key that ends input
)

# Voice recording instead of DTMF
response.record(
    action=action_url,
    method='POST',
    maxLength=self.recording_max_duration,
    playBeep=True
)
```

## Telegram Configuration

### Message Formatting

Customize message format in `telegram_sender.py`:

```python
# In send_recording_report() method
message = "📞 <b>CUSTOM HEADER</b>\n\n"
# Add custom fields, emojis, formatting
```

### Advanced Telegram Features

```python
# Send with specific parse mode
response = requests.post(url, json={
    'chat_id': self.chat_id,
    'text': message,
    'parse_mode': 'Markdown',  # or 'HTML', 'MarkdownV2'
    'disable_web_page_preview': True
})
```

### Send Buttons and Interactions

```python
# Add inline buttons to messages
keyboard = {
    'inline_keyboard': [
        [{'text': 'View Report', 'url': 'https://your-domain.com/report'}],
        [{'text': 'Download All', 'callback_data': 'download_all'}]
    ]
}
```

## CSV Processing Options

### Custom Phone Validation

Modify `csv_processor.py` for advanced validation:

```python
def validate_phone_number(self, phone: str) -> Optional[str]:
    # Add custom validation logic
    # Example: Only allow specific country codes
    allowed_countries = ['+1', '+44', '+91']
    if not any(phone.startswith(code) for code in allowed_countries):
        return None
    # ... rest of validation
```

### Multiple CSV Columns

Process additional data from CSV:

```python
# In main script, modify phone_info processing
for phone_info in valid_numbers:
    custom_field = phone_info.get('custom_column')
    # Use custom field in calls or messages
```

## Logging Configuration

### Log Levels

```bash
# Available: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL=INFO
```

### Custom Log Handlers

Modify logging in `bulk_call_system.py`:

```python
# Add file rotation
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler(
    'bulk_call_system.log',
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5
)

# Add separate error log
error_handler = logging.FileHandler('errors.log')
error_handler.setLevel(logging.ERROR)
```

## Error Handling

### Retry Logic

Add retry mechanism for failed calls:

```python
# In voice_caller.py
import time
from functools import wraps

def retry_on_failure(max_retries=3, delay=5):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise
                    time.sleep(delay)
            return wrapper
    return decorator

# Use decorator
@retry_on_failure(max_retries=3, delay=10)
def make_call(self, phone_number: str, recipient_name: str = ''):
    # ... call logic
```

### Custom Error Notifications

```python
# In telegram_sender.py
def send_error_alert(self, error: str, context: dict):
    message = f"🚨 <b>ERROR ALERT</b>\n\n"
    message += f"Error: {error}\n"
    message += f"Context: {context}\n"
    return self.send_message(message)
```

## Performance Optimization

### Batch Processing

```python
# Process in smaller batches
batch_size = 50
for i in range(0, len(valid_numbers), batch_size):
    batch = valid_numbers[i:i + batch_size]
    voice_caller.process_calls_batch(batch)
    # Save intermediate results
```

### Parallel Processing

```python
# Use concurrent processing (advanced)
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=5) as executor:
    futures = [
        executor.submit(voice_caller.make_call, phone['formatted'])
        for phone in valid_numbers
    ]
    results = [future.result() for future in futures]
```

## Security Best Practices

### Environment Variables

Never hardcode credentials:

```python
# ❌ Bad
TWILIO_ACCOUNT_SID = "AC123456789"

# ✅ Good
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
```

### Input Validation

```python
# Validate all inputs
def validate_config(config: dict) -> bool:
    required = ['TWILIO_ACCOUNT_SID', 'TWILIO_AUTH_TOKEN']
    return all(key in config for key in required)
```

### API Key Protection

```bash
# Add config.env to .gitignore
echo "config.env" >> .gitignore

# Set file permissions
chmod 600 config.env
```

## Integration with Other Services

### Database Storage

```python
# Store results in database
import sqlite3

def save_to_database(call_results: list):
    conn = sqlite3.connect('calls.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS calls (
            phone_number TEXT,
            status TEXT,
            recording_url TEXT,
            timestamp DATETIME
        )
    ''')
    
    for call in call_results:
        cursor.execute('''
            INSERT INTO calls VALUES (?, ?, ?, ?)
        ''', (call['phone_number'], call['status'], 
              call['recording_url'], call['timestamp']))
    
    conn.commit()
    conn.close()
```

### Web Dashboard

Create a simple web dashboard:

```python
# dashboard.py
from flask import Flask, jsonify
import pandas as pd

app = Flask(__name__)

@app.route('/api/calls')
def get_call_stats():
    df = pd.read_csv('call_results.csv')
    stats = {
        'total': len(df),
        'successful': len(df[df['status'] == 'completed']),
        'failed': len(df[df['status'] == 'failed'])
    }
    return jsonify(stats)

if __name__ == '__main__':
    app.run(debug=True)
```

### Cloud Deployment

Deploy to cloud platforms:

```bash
# AWS Lambda
# Google Cloud Functions
# Azure Functions
```

## Monitoring and Analytics

### Call Metrics

```python
# Track key metrics
metrics = {
    'total_calls': len(call_results),
    'success_rate': successful_calls / total_calls * 100,
    'average_duration': calculate_average_duration(call_results),
    'cost_estimate': calculate_cost(call_results)
}
```

### Real-time Monitoring

```python
# Send real-time updates to Telegram
def send_progress_update(current, total, success_count):
    message = f"Progress: {current}/{total}\n"
    message += f"Successful: {success_count}\n"
    telegram_sender.send_message(message)
```

## Troubleshooting Advanced Issues

### Twilio Webhooks

If using custom TwiML servers:

```python
# Ensure your server is publicly accessible
# Use ngrok for testing: ngrok http 5000

# Configure webhook URL in Twilio console
```

### Recording Delays

```python
# Add delay before retrieving recordings
def get_recording_with_retry(self, call_sid: str, max_attempts=5):
    for attempt in range(max_attempts):
        recording = self.get_recording(call_sid)
        if recording:
            return recording
        time.sleep(10)  # Wait 10 seconds between attempts
    return None
```

## Custom Extensions

### Add Speech Recognition

```python
import speech_recognition as sr

def transcribe_recording(audio_url: str) -> str:
    # Download audio
    # Transcribe using speech recognition
    # Return transcribed text
    pass
```

### Add SMS Fallback

```python
def send_sms_fallback(phone_number: str, message: str):
    client.messages.create(
        body=message,
        from_=self.from_number,
        to=phone_number
    )
```

### Add Scheduled Calls

```python
import schedule
import time

def schedule_calls(csv_path: str, run_time: str):
    schedule.every().day.at(run_time).do(run_bulk_calls, csv_path)
    
    while True:
        schedule.run_pending()
        time.sleep(60)
```

This advanced configuration guide provides the foundation for customizing the Bulk Call System to meet your specific needs. Always test changes thoroughly before implementing in production.