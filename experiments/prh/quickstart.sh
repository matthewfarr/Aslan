#!/bin/bash
# Quick start script for PRH Jailbreak Transfer Experiment

echo "=================================================="
echo "  PRH Jailbreak Transfer Experiment - Quick Start"
echo "=================================================="
echo ""

# Check if we're in the right directory
if [ ! -f "run_experiment.py" ]; then
    echo "Error: Please run this script from experiments/prh/"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Prepare data
echo "Preparing datasets..."
python prepare_data.py

echo ""
echo "Setup complete! Ready to run experiment."
echo ""
echo "Usage:"
echo "  Full experiment:    python run_experiment.py"
echo "  Phase 1 only:       python run_experiment.py --phase 1"
echo "  Phase 2 only:       python run_experiment.py --phase 2"
echo "  Phase 3 only:       python run_experiment.py --phase 3"
echo "  Analysis only:      python run_experiment.py --analyze-only"
echo ""
echo "Run experiment now? [y/N]"
read -r response

if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    echo ""
    echo "Starting experiment..."
    python run_experiment.py
else
    echo "Experiment not started. Run manually when ready:"
    echo "  python run_experiment.py"
fi
