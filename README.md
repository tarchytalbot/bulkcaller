# Bulk Call System with Telegram Integration

A comprehensive Python system for automated bulk voice calling, message playback, user input recording, and Telegram notification delivery.

## Features

- **CSV Processing**: Read and validate phone numbers from CSV files
- **Bulk Voice Calling**: Automated calling using Twilio's Voice API
- **Message Playback**: Play pre-recorded audio messages to recipients
- **User Input Recording**: Capture DTMF (keypad) input or voice recordings
- **Telegram Integration**: Automatically send recordings and reports to Telegram
- **Rate Limiting**: Built-in rate limiting to comply with API constraints
- **Comprehensive Logging**: Detailed logging of all operations
- **Error Handling**: Robust error handling and reporting

## Prerequisites

- Python 3.8 or higher
- Twilio Account (with Voice API enabled)
- Telegram Bot (created via BotFather)
- Valid phone numbers in CSV format

## Installation

### 1. Clone or Download the Scripts

Download all the Python scripts to your working directory:
- `bulk_call_system.py` - Main orchestration script
- `csv_processor.py` - CSV processing module
- `voice_caller.py` - Voice calling module
- `telegram_sender.py` - Telegram integration module
- `requirements.txt` - Python dependencies

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the System

1. Copy the configuration template:
```bash
cp config.env.template config.env
```

2. Edit `config.env` with your credentials:

```bash
# Twilio Configuration
TWILIO_ACCOUNT_SID=your_actual_account_sid
TWILIO_AUTH_TOKEN=your_actual_auth_token
TWILIO_PHONE_NUMBER=+1234567890

# Telegram Configuration
TELEGRAM_BOT_TOKEN=your_actual_bot_token
TELEGRAM_CHAT_ID=your_actual_chat_id

# Voice Call Settings
CALL_MESSAGE_URL=https://your-domain.com/message.mp3
MAX_CALL_DURATION=60
RECORDING_MAX_DURATION=30

# Rate Limiting
CALLS_PER_MINUTE=10
DELAY_BETWEEN_CALLS=6

# Logging
LOG_LEVEL=INFO
```

### 4. Get Required API Keys

#### Twilio Setup:
1. Sign up at [twilio.com](https://www.twilio.com)
2. Navigate to Console → Settings → API Keys
3. Copy your Account SID and Auth Token
4. Purchase a Twilio phone number in your target region
5. Enable Voice API in your account settings

#### Telegram Setup:
1. Create a bot via [@BotFather](https://t.me/botfather) on Telegram
2. Copy the bot token (format: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)
3. Get your Chat ID:
   - Send a message to your bot
   - Visit: `https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates`
   - Find your chat ID in the response

#### Prepare Audio Message:
1. Create your pre-recorded message (MP3 format recommended)
2. Upload to a publicly accessible URL
3. Update `CALL_MESSAGE_URL` in your config file

## Usage

### Basic Usage

```bash
python bulk_call_system.py --csv your_numbers.csv
```

### Advanced Options

```bash
# Process CSV and make calls, then send results to Telegram
python bulk_call_system.py --csv numbers.csv --send-to-telegram

# Specify custom phone number column
python bulk_call_system.py --csv numbers.csv --phone-column contact_number

# Dry run - process CSV without making calls
python bulk_call_system.py --csv numbers.csv --dry-run

# Test mode - validate setup without actual API calls
python bulk_call_system.py --csv numbers.csv --test-mode

# Use custom config file
python bulk_call_system.py --csv numbers.csv --config my_config.env
```

### Command Line Arguments

- `--csv`: (Required) Path to CSV file containing phone numbers
- `--config`: Path to configuration file (default: `config.env`)
- `--phone-column`: Name of column containing phone numbers (default: `phone_number`)
- `--test-mode`: Run in test mode without actual calls
- `--send-to-telegram`: Send results to Telegram after completion
- `--dry-run`: Process CSV without making actual calls

## CSV Format

Your CSV file should contain at least one column with phone numbers. Example:

```csv
phone_number,name
+15551234567,John Smith
+15559876543,Jane Doe
+15551112233,Bob Johnson
```

### Supported Phone Number Formats:

- `+15551234567` (preferred)
- `15551234567` (will be formatted to +1 format)
- `555-123-4567` (will be cleaned and formatted)

## Output Files

The system generates several output files:

1. **call_results.csv**: Results of CSV processing with valid/invalid status
2. **call_report_YYYYMMDD_HHMMSS.txt**: Detailed call report with all results
3. **bulk_call_system_YYYYMMDD_HHMMSS.log**: Comprehensive operation log

## How It Works

### 1. CSV Processing
- Reads the CSV file
- Validates phone number formats
- Separates valid and invalid numbers
- Exports validation results

### 2. Voice Calling
- Uses Twilio's Voice API to make calls
- Plays pre-set audio message to recipients
- Waits for user input (DTMF or voice)
- Records the call if enabled

### 3. Recording Capture
- Retrieves call recordings from Twilio
- Stores recording URLs for each call
- Links recordings to specific phone numbers

### 4. Telegram Notification
- Sends summary report to Telegram
- Delivers individual recordings
- Provides status updates for each call

## Rate Limiting

The system includes built-in rate limiting to prevent API abuse:

- Default: 10 calls per minute
- Configurable via `CALLS_PER_MINUTE` setting
- Automatic delays between calls

## Error Handling

The system handles various error scenarios:

- Invalid phone numbers
- API connection failures
- Call failures
- Recording retrieval issues
- Telegram delivery failures

All errors are logged and reported in the final output.

## Troubleshooting

### Common Issues

1. **"Missing required configuration fields"**
   - Ensure all required fields are set in `config.env`
   - Check for typos in variable names
   - Verify no extra spaces in values

2. **"Column not found in CSV"**
   - Verify the column name matches `--phone-column` argument
   - Check CSV file format and headers
   - Ensure CSV uses proper comma separation

3. **"Failed to load CSV file"**
   - Verify file path is correct
   - Check file permissions
   - Ensure file is valid CSV format

4. **"No valid phone numbers to call"**
   - Check phone number formats
   - Ensure numbers include country codes
   - Review `call_results.csv` for validation details

5. **Telegram messages not sending**
   - Verify bot token is correct
   - Ensure chat ID is correct
   - Check that bot is started and has permission to send messages

## Best Practices

1. **Test First**: Always run with `--dry-run` before actual calls
2. **Start Small**: Test with a few numbers before large batches
3. **Monitor Logs**: Check log files for detailed operation history
4. **Rate Limiting**: Adjust `CALLS_PER_MINUTE` based on your Twilio plan
5. **Audio Quality**: Use high-quality audio files for message playback
6. **Regular Backups**: Keep backups of your CSV files and results

## Compliance and Legal

**IMPORTANT**: Always ensure compliance with:

- Local telemarketing laws and regulations
- Twilio's acceptable use policy
- Telegram's terms of service
- Privacy and data protection laws
- Do Not Call (DNC) regulations

Obtain proper consent before making automated calls and respect opt-out requests.

## Advanced Configuration

### Custom TwiML

For advanced call flows, you can host custom TwiML:

```python
# In voice_caller.py, modify generate_twiml_url() method
# to use your own TwiML server URL
response = VoiceResponse()
# Add your custom TwiML instructions
```

### Recording Types

Configure different recording types in Twilio console:
- Record from start
- Record on key press
- Record both legs
- Record with transcription

### Telegram Formatting

Customize Telegram messages in `telegram_sender.py`:
- Change message formatting
- Add custom emojis
- Include additional call metadata

## Support and Contributing

For issues, questions, or improvements:
1. Check the log files for detailed error information
2. Review the troubleshooting section
3. Verify all configuration settings
4. Test with small batches first

## License

This project is provided as-is for educational and legitimate business use. Users are responsible for ensuring compliance with all applicable laws and regulations.

## Disclaimer

This tool should only be used for legitimate purposes with proper consent. The developers are not responsible for misuse or any resulting legal consequences. Always obtain proper consent before making automated calls and respect recipient preferences.