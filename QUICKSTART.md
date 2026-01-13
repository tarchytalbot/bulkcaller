# Quick Start Guide

Get your Bulk Call System up and running in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Configure Your System

1. Copy the configuration template:
```bash
cp config.env.template config.env
```

2. Edit `config.env` with your credentials:
```bash
# Twilio (get from twilio.com/console)
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+15551234567

# Telegram (get from @BotFather)
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789
```

## Step 3: Prepare Your CSV

Create a CSV file with phone numbers (example `my_numbers.csv`):

```csv
phone_number,name
+15551234567,John Doe
+15559876543,Jane Smith
```

## Step 4: Test Your Setup

Run a dry run to test configuration:

```bash
python bulk_call_system.py --csv my_numbers.csv --dry-run
```

## Step 5: Make Your First Calls

```bash
# Basic call
python bulk_call_system.py --csv my_numbers.csv

# With Telegram notifications
python bulk_call_system.py --csv my_numbers.csv --send-to-telegram
```

## Common Commands

```bash
# Test without making calls
python bulk_call_system.py --csv numbers.csv --dry-run

# Send results to Telegram
python bulk_call_system.py --csv numbers.csv --send-to-telegram

# Use different column name
python bulk_call_system.py --csv numbers.csv --phone-column contact_number

# Custom config file
python bulk_call_system.py --csv numbers.csv --config my_config.env
```

## What You'll Get

- **call_results.csv**: Validation results for your numbers
- **call_report_TIMESTAMP.txt**: Detailed call report
- **bulk_call_system_TIMESTAMP.log**: Operation log
- **Telegram messages** (if enabled): Results and recordings

## Troubleshooting

**Problem**: "Missing required configuration fields"
- **Solution**: Check that all fields in `config.env` are filled in correctly

**Problem**: "Column not found in CSV"
- **Solution**: Use `--phone-column` to specify the correct column name

**Problem**: Calls not going through
- **Solution**: Verify Twilio credentials and phone number format

**Problem**: Telegram messages not sending
- **Solution**: Verify bot token and chat ID, ensure bot is started

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Test with a small batch first (2-3 numbers)
- Check log files for detailed information
- Customize settings in `config.env` as needed

## Need Help?

1. Check the log files: `bulk_call_system_*.log`
2. Review the README.md troubleshooting section
3. Verify all API keys are correct
4. Test with small batches before scaling up

## Important Reminders

✅ Always test with `--dry-run` first
✅ Start with small batches (2-3 numbers)
✅ Monitor your Twilio account balance
✅ Respect rate limits and regulations
✅ Keep your API keys secure

❌ Don't make large-scale calls without testing
❌ Don't share your API keys
❌ Don't ignore error messages in logs
❌ Don't call numbers without consent

Happy calling! 📞