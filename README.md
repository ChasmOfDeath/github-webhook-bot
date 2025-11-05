# GitHub Webhook Bot 🤖
**Discord & Telegram Notifications for GitHub Events**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/docker-supported-blue.svg)](https://docker.com/)

## 🔥 Features
- **Real-time GitHub notifications** to Discord and Telegram
- **Multiple event support**: Push, PR, Issues, Releases, Stars
- **Rich formatting** with embeds and markdown
- **Easy configuration** with interactive setup
- **Docker support** for easy deployment
- **Health monitoring** and management tools

## 🚀 Quick Start

### Installation
```bash
git clone https://github.com/ChasmOfDeath/github-webhook-bot.git
cd github-webhook-bot
./install.sh


Configuration

# Interactive setup
python3 setup_bot.py

# Or setup Telegram manually
python3 telegram_setup.py
Insert at cursor


Usage

# Start bot
python3 manage_bot.py start

# Check status
python3 manage_bot.py status

# Test notifications
python3 manage_bot.py test

# View logs
python3 manage_bot.py logs

📋 GitHub Webhook Setup

Go to your repository → Settings → Webhooks
Add webhook with URL: http://your-server:5000/webhook

Content type: application/json

Select events: Push, Pull requests, Issues, Releases, Stars
Add secret (optional but recommended)


🐳 Docker Deployment

# Build and run with Docker Compose
docker-compose up -d

# Check logs
docker-compose logs -f

📱 Platform Setup

Discord

Create a Discord webhook in your server
Copy the webhook URL
Add to configuration


Telegram

Create bot with @botfather

Get bot token
Send message to bot
Run python3 telegram_setup.py to get chat ID


🔧 Management Commands



Command
Description




start
Start the webhook bot


stop
Stop the webhook bot


restart
Restart the webhook bot


status
Show bot status and health


logs
View recent log entries


test
Send test notifications


webhook
Show webhook configuration info




📊 Supported Events


Push - Code pushes to repository

Pull Request - PR opened, closed, merged

Issues - Issue created, closed, reopened

Release - New releases published

Star - Repository starred/unstarred

Fork - Repository forked

Watch - Repository watched

⚙️ Configuration
Edit config/bot_config.json:

{
  "discord": {
    "webhook_url": "https://discord.com/api/webhooks/...",
    "enabled": true,
    "mention_role": "role_id_here"
  },
  "telegram": {
    "bot_token": "your_bot_token",
    "chat_id": "your_chat_id",
    "enabled": true
  },
  "github": {
    "secret": "webhook_secret",
    "events": ["push", "pull_request", "issues", "release", "star"]
  }
}
Insert at cursor


🔒 Security

Use HTTPS in production
Set GitHub webhook secret
Run behind reverse proxy (nginx)
Use firewall rules
Regular security updates


📄 License
MIT License - see [LICENSE](LICENSE) file

🤝 Contributing

Fork the repository
Create feature branch
Commit changes
Push to branch
Create Pull Request


🔧 Author
ChasmOfDeath - [GitHub](https://github.com/ChasmOfDeath)

