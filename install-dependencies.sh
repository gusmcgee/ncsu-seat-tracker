#!/bin/bash

# Simple dependency installation script
# Assumes Python 3 and Node.js are already installed

set -e  # Exit on any error

echo "Installing dependencies..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Install Python dependencies
echo "Installing Python packages..."
. venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Install Node.js dependencies
echo "Installing Node.js packages..."
cd my_scheduler
npm install
cd ..

# Install PM2 globally for process management
echo "Installing PM2 process manager..."
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux - use sudo for global npm packages
    sudo npm install -g pm2
else
    # macOS and other systems
    npm install -g pm2
fi

# Install ChromeDriver
echo "Checking ChromeDriver..."
if command -v chromedriver &> /dev/null; then
    echo "ChromeDriver already installed"
else
    echo "Installing ChromeDriver..."
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if command -v brew &> /dev/null; then
            brew install chromedriver
        else
            echo "⚠️  Homebrew not found. Please install ChromeDriver manually or install Homebrew first."
        fi
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux - Install Chromium and ChromeDriver
        echo "Installing Chromium and ChromeDriver for Linux..."
        
        # Update package list
        sudo apt-get update
        
        # Install Chromium browser
        sudo apt-get install -y chromium-browser
        
        # Install ChromeDriver
        sudo apt-get install -y chromium-chromedriver
        
        # Create symlink if chromedriver is not in standard location
        if [ ! -f "/usr/bin/chromedriver" ] && [ -f "/usr/lib/chromium-browser/chromedriver" ]; then
            sudo ln -sf /usr/lib/chromium-browser/chromedriver /usr/bin/chromedriver
        fi
        
        echo "Chromium browser and ChromeDriver installed"
    else
        echo "⚠️  Unsupported OS. Please install ChromeDriver manually."
    fi
fi

echo "All possibe dependencies installed!"
echo ""
echo "To activate the Python environment, run: source venv/bin/activate"
echo ""

