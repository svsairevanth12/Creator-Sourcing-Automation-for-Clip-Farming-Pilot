#!/usr/bin/env python3
"""
Creator Sourcing Automation - Main Entry Point

This is the main entry point for the Creator Sourcing Automation pipeline.
Run this script to start the creator discovery and analysis process.

Usage:
    python main.py [options]

Examples:
    python main.py --platform youtube --max-creators 50
    python main.py --platform linkedin --country US,EU
    python main.py --help
"""

import sys
import os

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import and run the main application
from src.main import main

if __name__ == "__main__":
    main()
