# -*- coding: utf-8 -*-
"""
Entry point for the Receipt Scanner and Analytics Course Project.
Subject: Cross-Platform Programming (Крос-платформне програмування).
Technologies: Python, PySide6, YOLO (Ultralytics), OpenCV, EasyOCR, SQLite, Matplotlib.
"""
import sys
import os
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QFontDatabase
from src.ui.main_window import MainWindow

def setup_application_font(app: QApplication):
    families = QFontDatabase.families()
    preferred = ["Segoe UI Variable Text", "Segoe UI", "Roboto", "Arial"]
    chosen = "Segoe UI"
    for p in preferred:
        if p in families:
            chosen = p
            break

    app_font = QFont(chosen, 10)
    app_font.setStyleStrategy(QFont.PreferAntialias)
    app_font.setHintingPreference(QFont.PreferFullHinting)
    app.setFont(app_font)

def main():
    # High DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("SmartReceiptScanner")
    app.setOrganizationName("CourseProject")

    setup_application_font(app)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
