#!/bin/bash

# Change to the script's directory
cd "$(dirname "$0")"

# Set environment variables from .env file if it exists
if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
fi

# Activate virtual environment using absolute path
source "$(dirname "$0")"/venv/bin/activate

# Run the Python script with the correct path
python "$(dirname "$0")"/src/main.py