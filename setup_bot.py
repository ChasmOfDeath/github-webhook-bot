#!/usr/bin/env python3
"""
GitHub Webhook Bot Setup
Interactive configuration setup
"""

import json
import os
from colorama import Fore, Style, init

init(autoreset=True)

def setup_bot_config():
    print(f"{Fore.RED}╔══════════════════════════════════════════════════════════════╗")
    print(f"{Fore.RED}║{Fore.YELLOW}              GITHUB WEBHOOK BOT SETUP                      {Fore.RED}║")
    print(f"{Fore.RED}║{Fore.CYAN}          Discord & Telegram Notifications                  {Fore.RED}║")
    print(f"{Fore.RED}╚══════════════════════════════════════════════════════════════╝")
    
    config = {
        "discord": {
            "webhook_url": "",
            "enabled": True,
            "mention_role": "",
            "avatar_url": "https://github.githubassets.com/images/modules/logos_page/GitHub-Mark.png"
        },
        "telegram": {
            "bot_token": "",
            "chat_id": "",
            "enabled": True
        },
        "github": {
            "secret": "",
            "events": ["push", "pull_request", "issues", "release", "star"]
        },
        "formatting": {
            "include_commits": True,
            "max_commits": 5,
            "include_diff_stats": True
        }
    }
    
    # Discord Setup
    print(f"\n{Fore.CYAN}🔵 Discord Configuration:")
    discord_webhook = input("Enter Discord Webhook URL (or press Enter to skip): ").strip()
    if discord_webhook:
        config['discord']['webhook_url'] = discord_webhook
        role_id = input("Enter Discord Role ID to mention (optional): ").strip()
        if role_id:
            config['discord']['mention_role'] = role_id
    else:
        config['discord']['enabled'] = False
    
    # Telegram Setup
    print(f"\n{Fore.BLUE}📱 Telegram Configuration:")
    telegram_token = input("Enter Telegram Bot Token (or press Enter to skip): ").strip()
    if telegram_token:
        config['telegram']['bot_token'] = telegram_token
        chat_id = input("Enter Telegram Chat ID: ").strip()
        config['telegram']['chat_id'] = chat_id
    else:
        config['telegram']['enabled'] = False
    
    # GitHub Setup
    print(f"\n{Fore.GREEN}🐙 GitHub Configuration:")
    github_secret = input("Enter GitHub Webhook Secret (optional): ").strip()
    if github_secret:
        config['github']['secret'] = github_secret
    
    # Events Selection
    print(f"\n{Fore.YELLOW}📋 Select Events to Monitor:")
    available_events = ["push", "pull_request", "issues", "release", "star", "fork", "watch"]
    selected_events = []
    
    for event in available_events:
        choice = input(f"Monitor {event} events? (Y/n): ").strip().lower()
        if choice != 'n':
            selected_events.append(event)
    
    config['github']['events'] = selected_events
    
    # Save configuration
    os.makedirs('config', exist_ok=True)
    with open('config/bot_config.json', 'w') as f:
        json.dump(config, f, indent=4)
    
    print(f"\n{Fore.GREEN}✅ Configuration saved to config/bot_config.json")
    
    # Create systemd service
    create_service = input(f"\n{Fore.CYAN}Create systemd service? (y/N): ").strip().lower()
    if create_service == 'y':
        create_systemd_service()
    
    print(f"\n{Fore.GREEN}🚀 Setup complete! Run: python webhook_bot.py")

def create_systemd_service():
    """Create systemd service file"""
    current_dir = os.getcwd()
    service_content = f"""[Unit]
Description=GitHub Webhook Bot
After=network.target

[Service]
Type=simple
User=webhook
WorkingDirectory={current_dir}
ExecStart=/usr/bin/python3 {current_dir}/webhook_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
"""
    
    with open('github-webhook-bot.service', 'w') as f:
        f.write(service_content)
    
    print(f"{Fore.GREEN}📄 Service file created: github-webhook-bot.service")
    print(f"{Fore.YELLOW}To install:")
    print(f"  sudo cp github-webhook-bot.service /etc/systemd/system/")
    print(f"  sudo systemctl enable github-webhook-bot")
    print(f"  sudo systemctl start github-webhook-bot")

if __name__ == "__main__":
    setup_bot_config()
