#!/bin/bash
# Installation script for TikTok Text Overlay Automation

echo "🚀 Installing TikTok Text Overlay Automation dependencies..."

# Check if we're on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "❌ This script is designed for macOS only"
    exit 1
fi

# Check if Homebrew is installed
if ! command -v brew &> /dev/null; then
    echo "❌ Homebrew not found. Please install Homebrew first:"
    echo "   /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
    exit 1
fi

echo "📦 Installing system dependencies..."
brew install ffmpeg python

echo "🐍 Installing Python packages..."
python3 -m pip install --upgrade pip
python3 -m pip install pyobjc-core pyobjc-framework-Quartz pyobjc-framework-Cocoa orjson tqdm

echo "✅ Installation complete!"
echo ""
echo "🧪 Testing setup..."
python3 test_setup.py

echo ""
echo "🎯 Next steps:"
echo "1. Add your video files to the 'in/' directory"
echo "2. Update map.json with your video-to-text mappings"
echo "3. Run: python3 batch_overlay.py"