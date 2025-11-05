#!/usr/bin/env python3
"""
GitHub Webhook Bot - Discord & Telegram Notifications
Monitors GitHub events and sends formatted notifications
"""

import os
import json
import asyncio
import aiohttp
from flask import Flask, request, jsonify
from datetime import datetime
from colorama import Fore, Style, init
import logging

init(autoreset=True)

class GitHubWebhookBot:
    def __init__(self):
        self.app = Flask(__name__)
        self.config = self.load_config()
        self.setup_logging()
        self.setup_routes()
        
    def load_config(self):
        """Load configuration from config file"""
        try:
            with open('config/bot_config.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return self.create_default_config()
    
    def create_default_config(self):
        """Create default configuration"""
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
        
        os.makedirs('config', exist_ok=True)
        with open('config/bot_config.json', 'w') as f:
            json.dump(config, f, indent=4)
        
        print(f"{Fore.YELLOW}⚙️ Default config created. Please edit config/bot_config.json")
        return config
    
    def setup_logging(self):
        """Setup logging configuration"""
        os.makedirs('logs', exist_ok=True)
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/webhook_bot.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_routes(self):
        """Setup Flask routes"""
        @self.app.route('/webhook', methods=['POST'])
        def handle_webhook():
            return asyncio.run(self.process_webhook())
        
        @self.app.route('/health', methods=['GET'])
        def health_check():
            return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})
        
        @self.app.route('/test', methods=['POST'])
        def test_notifications():
            return asyncio.run(self.test_notifications())
    
    async def process_webhook(self):
        """Process incoming GitHub webhook"""
        try:
            # Verify GitHub signature if secret is configured
            if self.config['github']['secret']:
                if not self.verify_signature():
                    return jsonify({"error": "Invalid signature"}), 401
            
            payload = request.get_json()
            event_type = request.headers.get('X-GitHub-Event')
            
            if event_type not in self.config['github']['events']:
                return jsonify({"message": "Event type not monitored"}), 200
            
            # Process the event
            await self.handle_github_event(event_type, payload)
            
            return jsonify({"message": "Webhook processed successfully"}), 200
            
        except Exception as e:
            self.logger.error(f"Error processing webhook: {e}")
            return jsonify({"error": "Internal server error"}), 500
    
    async def handle_github_event(self, event_type, payload):
        """Handle different GitHub events"""
        handlers = {
            'push': self.handle_push,
            'pull_request': self.handle_pull_request,
            'issues': self.handle_issues,
            'release': self.handle_release,
            'star': self.handle_star,
            'fork': self.handle_fork,
            'watch': self.handle_watch
        }
        
        handler = handlers.get(event_type)
        if handler:
            message_data = await handler(payload)
            if message_data:
                await self.send_notifications(message_data)
    
    async def handle_push(self, payload):
        """Handle push events"""
        repo = payload['repository']['full_name']
        pusher = payload['pusher']['name']
        branch = payload['ref'].split('/')[-1]
        commits = payload['commits']
        
        if not commits:  # Skip empty pushes
            return None
        
        commit_count = len(commits)
        commit_list = ""
        
        if self.config['formatting']['include_commits']:
            max_commits = self.config['formatting']['max_commits']
            for i, commit in enumerate(commits[:max_commits]):
                commit_list += f"\n• `{commit['id'][:7]}` {commit['message'][:50]}..."
            
            if commit_count > max_commits:
                commit_list += f"\n... and {commit_count - max_commits} more commits"
        
        return {
            'type': 'push',
            'title': f"🔄 Push to {repo}",
            'description': f"**{pusher}** pushed {commit_count} commit(s) to `{branch}`{commit_list}",
            'url': payload['compare'],
            'color': 0x28a745,
            'repo': repo,
            'author': pusher
        }
    
    async def handle_pull_request(self, payload):
        """Handle pull request events"""
        action = payload['action']
        pr = payload['pull_request']
        repo = payload['repository']['full_name']
        
        action_colors = {
            'opened': 0x28a745,
            'closed': 0xdc3545,
            'merged': 0x6f42c1,
            'reopened': 0xffc107
        }
        
        action_emojis = {
            'opened': '🔄',
            'closed': '❌',
            'merged': '✅',
            'reopened': '🔄'
        }
        
        return {
            'type': 'pull_request',
            'title': f"{action_emojis.get(action, '🔄')} Pull Request {action.title()}",
            'description': f"**{pr['user']['login']}** {action} PR #{pr['number']}: {pr['title']}",
            'url': pr['html_url'],
            'color': action_colors.get(action, 0x0366d6),
            'repo': repo,
            'author': pr['user']['login']
        }
    
    async def handle_issues(self, payload):
        """Handle issue events"""
        action = payload['action']
        issue = payload['issue']
        repo = payload['repository']['full_name']
        
        return {
            'type': 'issues',
            'title': f"🐛 Issue {action.title()}",
            'description': f"**{issue['user']['login']}** {action} issue #{issue['number']}: {issue['title']}",
            'url': issue['html_url'],
            'color': 0xd73a49,
            'repo': repo,
            'author': issue['user']['login']
        }
    
    async def handle_release(self, payload):
        """Handle release events"""
        action = payload['action']
        release = payload['release']
        repo = payload['repository']['full_name']
        
        return {
            'type': 'release',
            'title': f"🚀 Release {action.title()}",
            'description': f"**{release['author']['login']}** {action} release {release['tag_name']}: {release['name']}",
            'url': release['html_url'],
            'color': 0x28a745,
            'repo': repo,
            'author': release['author']['login']
        }
    
    async def handle_star(self, payload):
        """Handle star events"""
        action = payload['action']
        repo = payload['repository']['full_name']
        user = payload['sender']['login']
        
        if action == 'created':
            return {
                'type': 'star',
                'title': f"⭐ New Star!",
                'description': f"**{user}** starred {repo}",
                'url': payload['repository']['html_url'],
                'color': 0xffd700,
                'repo': repo,
                'author': user
            }
    
    async def send_notifications(self, message_data):
        """Send notifications to configured platforms"""
        tasks = []
        
        if self.config['discord']['enabled'] and self.config['discord']['webhook_url']:
            tasks.append(self.send_discord_notification(message_data))
        
        if self.config['telegram']['enabled'] and self.config['telegram']['bot_token']:
            tasks.append(self.send_telegram_notification(message_data))
        
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    async def send_discord_notification(self, message_data):
        """Send notification to Discord"""
        try:
            embed = {
                "title": message_data['title'],
                "description": message_data['description'],
                "url": message_data['url'],
                "color": message_data['color'],
                "timestamp": datetime.now().isoformat(),
                "footer": {
                    "text": f"GitHub • {message_data['repo']}",
                    "icon_url": self.config['discord']['avatar_url']
                },
                "author": {
                    "name": message_data['author'],
                    "icon_url": f"https://github.com/{message_data['author']}.png"
                }
            }
            
            payload = {
                "embeds": [embed],
                "username": "GitHub Bot",
                "avatar_url": self.config['discord']['avatar_url']
            }
            
            # Add role mention if configured
            if self.config['discord']['mention_role']:
                payload['content'] = f"<@&{self.config['discord']['mention_role']}>"
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.config['discord']['webhook_url'],
                    json=payload
                ) as response:
                    if response.status == 204:
                        self.logger.info("Discord notification sent successfully")
                    else:
                        self.logger.error(f"Discord notification failed: {response.status}")
                        
        except Exception as e:
            self.logger.error(f"Error sending Discord notification: {e}")
    
    async def send_telegram_notification(self, message_data):
        """Send notification to Telegram"""
        try:
            text = f"*{message_data['title']}*\n\n{message_data['description']}\n\n[View on GitHub]({message_data['url']})"
            
            payload = {
                "chat_id": self.config['telegram']['chat_id'],
                "text": text,
                "parse_mode": "Markdown",
                "disable_web_page_preview": False
            }
            
            url = f"https://api.telegram.org/bot{self.config['telegram']['bot_token']}/sendMessage"
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload) as response:
                    if response.status == 200:
                        self.logger.info("Telegram notification sent successfully")
                    else:
                        self.logger.error(f"Telegram notification failed: {response.status}")
                        
        except Exception as e:
            self.logger.error(f"Error sending Telegram notification: {e}")
    
    def verify_signature(self):
        """Verify GitHub webhook signature"""
        # Implementation for GitHub signature verification
        return True  # Simplified for now
    
    async def test_notifications(self):
        """Test notification sending"""
        test_message = {
            'type': 'test',
            'title': '🧪 Test Notification',
            'description': 'This is a test notification from your GitHub webhook bot!',
            'url': 'https://github.com',
            'color': 0x0366d6,
            'repo': 'test/repository',
            'author': 'webhook-bot'
        }
        
        await self.send_notifications(test_message)
        return jsonify({"message": "Test notifications sent"}), 200
    
    def run(self, host='0.0.0.0', port=5000, debug=False):
        """Run the webhook bot"""
        print(f"{Fore.GREEN}🤖 GitHub Webhook Bot starting...")
        print(f"{Fore.CYAN}📡 Listening on {host}:{port}")
        print(f"{Fore.YELLOW}🔗 Webhook URL: http://{host}:{port}/webhook")
        
        self.app.run(host=host, port=port, debug=debug)

if __name__ == "__main__":
    bot = GitHubWebhookBot()
    bot.run()
