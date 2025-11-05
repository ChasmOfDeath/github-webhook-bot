#!/usr/bin/env python3
"""
Telegram Bot Setup Helper
Get chat ID and test Telegram integration
"""

import requests
import json
from colorama import Fore, Style, init

init(autoreset=True)

def get_telegram_chat_id(bot_token):
    """Get chat ID from Telegram bot"""
    try:
        url = f"https://api.telegram.org/bot{bot_token}/getUpdates"
        response = requests.get(url)
        
        if response.status_code == 200:
            data = response.json()
            
            if data['result']:
                print(f"{Fore.GREEN}📱 Available Chats:")
                for update in data['result'][-5:]:  # Show last 5 updates
                    if 'message' in update:
                        chat = update['message']['chat']
                        print(f"  Chat ID: {chat['id']}")
                        print(f"  Type: {chat['type']}")
                        if 'title' in chat:
                            print(f"  Title: {chat['title']}")
                        if 'username' in chat:
                            print(f"  Username: @{chat['username']}")
                        print()
                
                return data['result'][-1]['message']['chat']['id']
            else:
                print(f"{Fore.YELLOW}⚠️ No messages found. Send a message to your bot first!")
                return None
        else:
            print(f"{Fore.RED}❌ Error getting updates: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"{Fore.RED}❌ Error: {e}")
        return None

def test_telegram_message(bot_token, chat_id):
    """Test sending a message to Telegram"""
    try:
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        
        payload = {
            "chat_id": chat_id,
            "text": "🤖 GitHub Webhook Bot Test\n\nYour Telegram integration is working!",
            "parse_mode": "Markdown"
        }
        
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            print(f"{Fore.GREEN}✅ Test message sent successfully!")
            return True
        else:
            print(f"{Fore.RED}❌ Failed to send message: {response.status_code}")
            print(response.text)
            return False
            
    except Exception as e:
        print(f"{Fore.RED}❌ Error: {e}")
        return False

def main():
    print(f"{Fore.RED}╔══════════════════════════════════════════════════════════════╗")
    print(f"{Fore.RED}║{Fore.YELLOW}              TELEGRAM BOT SETUP HELPER                     {Fore.RED}║")
    print(f"{Fore.RED}╚══════════════════════════════════════════════════════════════╝")
    
    print(f"\n{Fore.CYAN}📱 Telegram Bot Setup:")
    print(f"1. Create a bot with @BotFather on Telegram")
    print(f"2. Get your bot token")
    print(f"3. Send a message to your bot")
    print(f"4. Run this script to get your chat ID")
    
    bot_token = input(f"\n{Fore.YELLOW}Enter your Telegram bot token: ").strip()
    
    if not bot_token:
        print(f"{Fore.RED}❌ Bot token is required!")
        return
    
    print(f"\n{Fore.CYAN}🔍 Getting chat ID...")
    chat_id = get_telegram_chat_id(bot_token)
    
    if chat_id:
        print(f"\n{Fore.GREEN}✅ Chat ID found: {chat_id}")
        
        test = input(f"\n{Fore.YELLOW}Send test message? (Y/n): ").strip().lower()
        if test != 'n':
            test_telegram_message(bot_token, chat_id)
        
        print(f"\n{Fore.CYAN}📋 Configuration:")
        print(f'  "bot_token": "{bot_token}",')
        print(f'  "chat_id": "{chat_id}"')
    else:
        print(f"\n{Fore.RED}❌ Could not get chat ID. Make sure you've sent a message to your bot!")

if __name__ == "__main__":
    main()
