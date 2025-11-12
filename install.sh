#!/bin/bash

echo "============================================================"
echo "NSE Trading Agent - Installation Script"
echo "============================================================"

# Check Python version
echo "Checking Python version..."
python3 --version

# Install pip if not present
if ! command -v pip &> /dev/null; then
    echo "Installing pip..."
    curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py
    python3 get-pip.py
    rm get-pip.py
fi

# Install dependencies
echo "Installing Python dependencies..."
pip install --user -r requirements.txt

echo ""
echo "============================================================"
echo "Installation Complete!"
echo "============================================================"
echo ""
echo "Quick Start:"
echo "1. Review and edit config.json to customize settings"
echo "2. Run examples: python3 example_usage.py"
echo "3. Run trading agent: python3 trading_agent.py --mode once"
echo ""
echo "For more information, see README.md"
echo "============================================================"
