#!/usr/bin/env python3
"""
GitHub Webhook Bot Management
Start, stop, monitor the bot
"""

import os
import sys
import json
import subprocess
import requests
import time
import signal
from colorama import Fore, Style, init

init(autoreset=True)

class BotManager:
    def __init__(self):
        self.config_file = 'config/bot_config.json'
        self.pid_file = 'webhook_bot.pid'
        self.log_file = 'logs/webhook_bot.log'
        
    def start_bot(self):
        """Start the webhook bot"""
        if self.is_running():
            print(f"{Fore.YELLOW}⚠️ Bot is already running!")
            return
        
        print(f"{Fore.GREEN}🚀 Starting GitHub Webhook Bot...")
        
        # Start bot as background process
        process = subprocess.Popen([
            sys.executable, 'webhook_bot.py'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Save PID
        with open(self.pid_file, 'w') as f:
            f.write(str(process.pid))
        
        time.sleep(2)  # Give it time to start
        
        if self.is_running():
            print(f"{Fore.GREEN}✅ Bot started successfully!")
            print(f"{Fore.CYAN}📡 PID: {process.pid}")
            self.status()
        else:
            print(f"{Fore.RED}❌ Failed to start bot")
    
    def stop_bot(self):
        """Stop the webhook bot"""
        if not self.is_running():
            print(f"{Fore.YELLOW}⚠️ Bot is not running!")
            return
        
        try:
            with open(self.pid_file, 'r') as f:
                pid = int(f.read().strip())
            
            print(f"{Fore.YELLOW}🛑 Stopping bot (PID: {pid})...")
            os.kill(pid, signal.SIGTERM)
            
            # Wait for graceful shutdown
            time.sleep(2)
            
            if not self.is_running():
                os.remove(self.pid_file)
                print(f"{Fore.GREEN}✅ Bot stopped successfully!")
            else:
                # Force kill if needed
                os.kill(pid, signal.SIGKILL)
                os.remove(self.pid_file)
                print(f"{Fore.RED}🔥 Bot force stopped!")
                
        except Exception as e:
            print(f"{Fore.RED}❌ Error stopping bot: {e}")
    
    def restart_bot(self):
        """Restart the webhook bot"""
        print(f"{Fore.CYAN}🔄 Restarting bot...")
        self.stop_bot()
        time.sleep(1)
        self.start_bot()
    
    def is_running(self):
        """Check if bot is running"""
        if not os.path.exists(self.pid_file):
            return False
        
        try:
            with open(self.pid_file, 'r') as f:
                pid = int(f.read().strip())
            
            # Check if process exists
            os.kill(pid, 0)
            return True
        except (OSError, ValueError):
            # Process doesn't exist, clean up PID file
            if os.path.exists(self.pid_file):
                os.remove(self.pid_file)
            return False
    
    def status(self):
        """Show bot status"""
        print(f"\n{Fore.CYAN}📊 Bot Status:")
        
        if self.is_running():
            with open(self.pid_file, 'r') as f:
                pid = f.read().strip()
            print(f"  Status: {Fore.GREEN}✅ Running")
            print(f"  PID: {pid}")
            
            # Test health endpoint
            try:
                response = requests.get('http://localhost:5000/health', timeout=5)
                if response.status_code == 200:
                    print(f"  Health: {Fore.GREEN}✅ Healthy")
                    data = response.json()
                    print(f"  Uptime: {data.get('timestamp', 'Unknown')}")
                else:
                    print(f"  Health: {Fore.RED}❌ Unhealthy")
            except:
                print(f"  Health: {Fore.YELLOW}⚠️ Cannot connect")
        else:
            print(f"  Status: {Fore.RED}❌ Not running")
        
        # Show configuration
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                config = json.load(f)
            
            print(f"\n{Fore.CYAN}⚙️ Configuration:")
            print(f"  Discord: {Fore.GREEN if config['discord']['enabled'] else Fore.RED}{'✅' if config['discord']['enabled'] else '❌'}")
            print(f"  Telegram: {Fore.GREEN if config['telegram']['enabled'] else Fore.RED}{'✅' if config['telegram']['enabled'] else '❌'}")
            print(f"  Events: {', '.join(config['github']['events'])}")
    
    def logs(self, lines=50):
        """Show recent logs"""
        if os.path.exists(self.log_file):
            print(f"{Fore.CYAN}📋 Recent Logs ({lines} lines):")
            subprocess.run(['tail', f'-{lines}', self.log_file])
        else:
            print(f"{Fore.YELLOW}⚠️ No log file found")
    
    def test_notifications(self):
        """Test notification sending"""
        if not self.is_running():
            print(f"{Fore.RED}❌ Bot is not running!")
            return
        
        try:
            print(f"{Fore.CYAN}🧪 Sending test notifications...")
            response = requests.post('http://localhost:5000/test', timeout=10)
            
            if response.status_code == 200:
                print(f"{Fore.GREEN}✅ Test notifications sent!")
            else:
                print(f"{Fore.RED}❌ Test failed: {response.status_code}")
                
        except Exception as e:
            print(f"{Fore.RED}❌ Error sending test: {e}")
    
    def show_webhook_url(self):
        """Show webhook URL for GitHub"""
        print(f"{Fore.CYAN}🔗 GitHub Webhook Configuration:")
        print(f"  URL: http://your-server:5000/webhook")
        print(f"  Content Type: application/json")
        print(f"  Events: push, pull_request, issues, release, star")
        print(f"\n{Fore.YELLOW}💡 Don't forget to:")
        print(f"  1. Replace 'your-server' with your actual server IP/domain")
        print(f"  2. Open port 5000 in your firewall")
        print(f"  3. Use HTTPS in production (consider nginx proxy)")

def main():
    manager = BotManager()
    
    if len(sys.argv) < 2:
        print(f"{Fore.RED}╔══════════════════════════════════════════════════════════════╗")
        print(f"{Fore.RED}║{Fore.YELLOW}              GITHUB WEBHOOK BOT MANAGER                    {Fore.RED}║")
        print(f"{Fore.RED}╚══════════════════════════════════════════════════════════════╝")
        print(f"\n{Fore.CYAN}Usage: python manage_bot.py <command>")
        print(f"\n{Fore.YELLOW}Commands:")
        print(f"  start     - Start the webhook bot")
        print(f"  stop      - Stop the webhook bot")
        print(f"  restart   - Restart the webhook bot")
        print(f"  status    - Show bot status")
        print(f"  logs      - Show recent logs")
        print(f"  test      - Send test notifications")
        print(f"  webhook   - Show webhook URL info")
        return
    
    command = sys.argv[1].lower()
    
    commands = {
        'start': manager.start_bot,
        'stop': manager.stop_bot,
        'restart': manager.restart_bot,
        'status': manager.status,
        'logs': manager.logs,
        'test': manager.test_notifications,
        'webhook': manager.show_webhook_url
    }
    
    if command in commands:
        commands[command]()
    else:
        print(f"{Fore.RED}❌ Unknown command: {command}")

if __name__ == "__main__":
    main()
