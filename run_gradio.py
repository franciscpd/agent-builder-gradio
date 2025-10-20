#!/usr/bin/env python
"""Run the Gradio UI server."""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from app.ui.main import launch_ui

if __name__ == "__main__":
    launch_ui()

