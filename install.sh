#!/bin/bash

echo "🤖 GitHub Webhook Bot Installation"
echo "=================================="

# Check Python version
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "Python version: $python_version"

if [[ $(echo "$python_version >= 3.8" | bc -l) -eq 0 ]]; then
    echo "❌ Python 3.8+ required"
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

# Create directories
echo "📁 Creating directories..."
mkdir -p config logs

# Make scripts executable
chmod +x manage_bot.py setup_bot.py telegram_setup.py

# Run setup
echo "⚙️ Running setup..."
python3 setup_bot.py

echo "✅ Installation complete!"
echo ""
echo "🚀 Next steps:"
echo "1. python3 manage_bot.py start"
echo "2. Configure GitHub webhook: python3 manage_bot.py webhook"
echo "3. Test notifications: python3 manage_bot.py test"
