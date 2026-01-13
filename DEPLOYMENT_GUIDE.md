# Deployment Guide - Production Setup

## Overview

This guide covers deploying the bulk call system to production with a publicly accessible webhook server.

## Deployment Options

### Option 1: ngrok (Quick Testing)

**Best for**: Testing, development, small-scale use

**Pros**:
- Quick setup (5 minutes)
- No server required
- Free tier available

**Cons**:
- URL changes on restart (free tier)
- Session timeouts
- Not suitable for production

**Setup**:
```bash
# 1. Install ngrok
# Download from https://ngrok.com/download

# 2. Start ngrok
ngrok http 5000

# 3. Copy the HTTPS URL
# Example: https://abc123.ngrok.io

# 4. Update config.env
WEBHOOK_URL=https://abc123.ngrok.io

# 5. Run the system
python bulk_call_system_updated.py --csv numbers.csv
```

### Option 2: Cloud Server (Recommended for Production)

**Best for**: Production use, high volume

**Pros**:
- Permanent URL
- Full control
- Scalable
- Professional

**Cons**:
- Requires server management
- Monthly cost ($5-20/month)

#### Using DigitalOcean Droplet

```bash
# 1. Create a droplet (Ubuntu 22.04)
# Choose: $6/month plan (1GB RAM)

# 2. SSH into your server
ssh root@your-server-ip

# 3. Install dependencies
apt update
apt install -y python3 python3-pip nginx certbot python3-certbot-nginx

# 4. Clone your project
cd /opt
git clone your-repo-url bulk-call-system
cd bulk-call-system

# 5. Install Python packages
pip3 install -r requirements.txt

# 6. Configure environment
cp config.env.template config.env
nano config.env
# Set WEBHOOK_URL=https://your-domain.com

# 7. Set up systemd service
cat > /etc/systemd/system/webhook.service << EOF
[Unit]
Description=Bulk Call Webhook Server
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/bulk-call-system
ExecStart=/usr/bin/python3 webhook_server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# 8. Start service
systemctl daemon-reload
systemctl enable webhook
systemctl start webhook

# 9. Configure nginx
cat > /etc/nginx/sites-available/webhook << EOF
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
    }
}
EOF

ln -s /etc/nginx/sites-available/webhook /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx

# 10. Set up SSL
certbot --nginx -d your-domain.com

# 11. Test
curl https://your-domain.com/health
```

#### Using AWS EC2

```bash
# 1. Launch EC2 instance (t2.micro for free tier)
# Choose: Ubuntu 22.04 LTS

# 2. Configure security group
# Allow: Port 80 (HTTP), Port 443 (HTTPS), Port 22 (SSH)

# 3. SSH into instance
ssh -i your-key.pem ubuntu@your-ec2-ip

# 4. Follow same steps as DigitalOcean above
```

### Option 3: Heroku (Easy Cloud Deployment)

**Best for**: Quick production deployment

**Setup**:
```bash
# 1. Install Heroku CLI
# Download from https://devcenter.heroku.com/articles/heroku-cli

# 2. Login
heroku login

# 3. Create app
heroku create your-app-name

# 4. Create Procfile
echo "web: python webhook_server.py" > Procfile

# 5. Set environment variables
heroku config:set TWILIO_ACCOUNT_SID=your_sid
heroku config:set TWILIO_AUTH_TOKEN=your_token
heroku config:set TELEGRAM_BOT_TOKEN=your_token
heroku config:set TELEGRAM_CHAT_ID=your_chat_id

# 6. Deploy
git add .
git commit -m "Deploy webhook server"
git push heroku main

# 7. Get your URL
heroku info
# Use the Web URL as your WEBHOOK_URL
```

### Option 4: Railway.app (Modern Alternative)

**Best for**: Easy deployment with modern interface

**Setup**:
```bash
# 1. Go to railway.app and sign up

# 2. Create new project from GitHub repo

# 3. Add environment variables in Railway dashboard:
TWILIO_ACCOUNT_SID=your_sid
TWILIO_AUTH_TOKEN=your_token
TELEGRAM_BOT_TOKEN=your_token
TELEGRAM_CHAT_ID=your_chat_id
PORT=5000

# 4. Deploy automatically on push

# 5. Get your public URL from Railway dashboard
```

## Production Configuration

### Environment Variables

```bash
# Production config.env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_production_token
TWILIO_PHONE_NUMBER=+15551234567

TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789

# Use your production URL
WEBHOOK_URL=https://your-domain.com
WEBHOOK_PORT=5000

# Production settings
MAX_CALL_DURATION=300
CALLS_PER_MINUTE=10
DELAY_BETWEEN_CALLS=6
LOG_LEVEL=INFO
```

### Security Hardening

#### 1. Validate Twilio Requests

Update `webhook_server.py`:

```python
from twilio.request_validator import RequestValidator

validator = RequestValidator(os.getenv('TWILIO_AUTH_TOKEN'))

@app.before_request
def validate_twilio_request():
    # Skip validation for health check
    if request.path == '/health':
        return
    
    # Get Twilio signature
    signature = request.headers.get('X-Twilio-Signature', '')
    
    # Validate
    url = request.url
    params = request.form.to_dict()
    
    if not validator.validate(url, params, signature):
        abort(403)
```

#### 2. Use HTTPS Only

```python
@app.before_request
def force_https():
    if not request.is_secure and not request.headers.get('X-Forwarded-Proto') == 'https':
        return redirect(request.url.replace('http://', 'https://'), code=301)
```

#### 3. Rate Limiting

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["100 per minute"]
)

@app.route('/voice', methods=['POST'])
@limiter.limit("10 per minute")
def voice():
    # ... existing code
```

### Monitoring

#### 1. Application Monitoring

```python
# Add to webhook_server.py
import logging
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler(
    'webhook.log',
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5
)
handler.setFormatter(logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
))
app.logger.addHandler(handler)
app.logger.setLevel(logging.INFO)
```

#### 2. Health Monitoring

Set up monitoring service (UptimeRobot, Pingdom):
- Monitor: `https://your-domain.com/health`
- Check interval: 5 minutes
- Alert on failure

#### 3. Log Aggregation

Use services like:
- Papertrail
- Loggly
- CloudWatch (AWS)
- Stackdriver (GCP)

### Backup and Recovery

#### 1. Database Backup (if using)

```bash
# Backup call data
sqlite3 calls.db .dump > backup_$(date +%Y%m%d).sql

# Automated backup
crontab -e
# Add: 0 2 * * * /path/to/backup_script.sh
```

#### 2. Configuration Backup

```bash
# Backup config
cp config.env config.env.backup.$(date +%Y%m%d)

# Store securely (encrypted)
gpg -c config.env.backup.$(date +%Y%m%d)
```

### Scaling

#### Horizontal Scaling

```bash
# Use load balancer with multiple webhook servers
# Configure nginx upstream:

upstream webhook_backend {
    server 127.0.0.1:5000;
    server 127.0.0.1:5001;
    server 127.0.0.1:5002;
}

server {
    location / {
        proxy_pass http://webhook_backend;
    }
}
```

#### Vertical Scaling

```bash
# Increase server resources
# Upgrade to larger instance:
# - More RAM for handling concurrent calls
# - More CPU for processing
```

### Performance Optimization

#### 1. Use Gunicorn

```bash
# Install
pip install gunicorn

# Run with workers
gunicorn -w 4 -b 0.0.0.0:5000 webhook_server:app

# Update systemd service
ExecStart=/usr/bin/gunicorn -w 4 -b 127.0.0.1:5000 webhook_server:app
```

#### 2. Enable Caching

```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@app.route('/health')
@cache.cached(timeout=60)
def health():
    return {'status': 'healthy'}
```

### Disaster Recovery

#### 1. Backup Plan

- Daily config backups
- Weekly full system backups
- Store backups off-site
- Test restore procedures monthly

#### 2. Failover Plan

- Secondary server ready
- DNS failover configured
- Automated health checks
- Alert system in place

### Cost Optimization

#### Twilio Costs

- Voice calls: ~$0.013/minute
- Phone number: ~$1/month
- Total for 1000 calls (5 min avg): ~$65

#### Server Costs

- DigitalOcean: $6/month
- AWS EC2 t2.micro: Free tier / $8/month
- Heroku: Free tier / $7/month
- Railway: Free tier / $5/month

#### Total Monthly Cost Estimate

- Small scale (100 calls/month): ~$15
- Medium scale (1000 calls/month): ~$75
- Large scale (10000 calls/month): ~$700

## Testing Production Setup

```bash
# 1. Test webhook health
curl https://your-domain.com/health

# 2. Run webhook tests
python test_webhook.py

# 3. Test with single call
python bulk_call_system_updated.py --csv test_single.csv

# 4. Monitor logs
tail -f webhook.log

# 5. Check Telegram messages
# Verify real-time delivery
```

## Maintenance

### Daily Tasks
- Check webhook server status
- Monitor Telegram for errors
- Review call logs

### Weekly Tasks
- Review call reports
- Check Twilio account balance
- Update dependencies if needed

### Monthly Tasks
- Review and optimize costs
- Test backup restoration
- Update security patches
- Review and archive old logs

## Troubleshooting Production Issues

### Webhook Server Down

```bash
# Check status
systemctl status webhook

# Restart
systemctl restart webhook

# Check logs
journalctl -u webhook -n 100
```

### High Latency

```bash
# Check server resources
htop

# Check nginx logs
tail -f /var/log/nginx/access.log

# Optimize gunicorn workers
# Increase workers: -w 8
```

### SSL Certificate Issues

```bash
# Renew certificate
certbot renew

# Test renewal
certbot renew --dry-run
```

## Support and Resources

- Twilio Documentation: https://www.twilio.com/docs
- Flask Documentation: https://flask.palletsprojects.com/
- Nginx Documentation: https://nginx.org/en/docs/
- Let's Encrypt: https://letsencrypt.org/

---

**Remember**: Always test thoroughly in a staging environment before deploying to production!