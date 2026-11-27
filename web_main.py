# -*- coding: utf-8 -*-
"""
Entry point for Mobile Web Companion Server.
Run this script to access the receipt scanner from any smartphone on Wi-Fi.
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.web.server import start_mobile_server

if __name__ == "__main__":
    start_mobile_server()
