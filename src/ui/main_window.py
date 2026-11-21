# -*- coding: utf-8 -*-
"""
Main Application Window for Cross-Platform Receipt Scanner & Analytics.
Features:
  - Clean, modern FinTech navigation with Emerald accents.
  - Compact icon-only Theme Switcher (Moon / Sun).
  - Unified Profile & Account Management Dialog (Edit Profile, Switch Account, Logout).
  - Light & Dark theme support without color bleed or dark artifacts.
"""
from typing import Dict, Any, Optional
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QPushButton, QGraphicsBlurEffect
)

from src.database.db_manager import DatabaseManager
from src.ui.scanner_tab import ScannerTab
from src.ui.analytics_tab import AnalyticsTab
from src.ui.history_tab import HistoryTab
from src.ui.auth_overlay import AuthOverlay
from src.ui.theme import DARK_STYLESHEET, LIGHT_STYLESHEET
from src.ui.icons import get_icon


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ReceiptScanner AI | Розумний сканер та фінансова аналітика")
        self.resize(1240, 860)
        self.setMinimumSize(980, 700)

        # Initialize Database & User Session
        self.db = DatabaseManager()
        all_users = self.db.get_all_users()
        if all_users:
            self.current_user: Optional[Dict[str, Any]] = all_users[0]
            self.db.set_current_user(self.current_user['id'], self.current_user['username'])
        else:
            self.current_user: Optional[Dict[str, Any]] = None
            self.db.set_current_user(None, None)
        self.is_dark_theme: bool = True

        # Apply Stylesheet
        self.setStyleSheet(DARK_STYLESHEET)

        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        central_widget.setObjectName("CentralWidget")
        central_widget.setAutoFillBackground(True)
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(12, 10, 12, 12)
        main_layout.setSpacing(8)

        # Tab Widget
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(False)
        self.tabs.setUsesScrollButtons(False)

        self.scanner_tab = ScannerTab(self.db)
        self.analytics_tab = AnalyticsTab(self.db)
        self.history_tab = HistoryTab(self.db)

        # Cross-tab signals
        self.scanner_tab.receipt_saved_signal.connect(self.on_receipt_saved)

        self.tabs.addTab(self.scanner_tab, get_icon("scan", "#E86A33", 18), "  Сканер чеків  ")
        self.tabs.addTab(self.analytics_tab, get_icon("analytics", "#3A86FF", 18), "  Аналітика  ")
        self.tabs.addTab(self.history_tab, get_icon("history", "#F6AE2D", 18), "  Історія  ")

        self.tabs.currentChanged.connect(self.on_tab_changed)

        # Top Right Corner: Theme Switcher & Single Unified Account Management Button
        corner_box = QWidget()
        c_layout = QHBoxLayout(corner_box)
        c_layout.setContentsMargins(0, 0, 8, 4)
        c_layout.setSpacing(8)
        c_layout.setAlignment(Qt.AlignVCenter)

        # 1. Icon-only Theme Toggle (Sun / Moon)
        self.btn_theme = QPushButton()
        self.btn_theme.setObjectName("ThemeToggleBtn")
        self.btn_theme.setIcon(get_icon("moon", "#F6AE2D", 18))
        self.btn_theme.setCursor(Qt.PointingHandCursor)
        self.btn_theme.setToolTip("Перемкнути кольорову тему (Темна / Світла)")
        self.btn_theme.clicked.connect(self.toggle_theme)
        c_layout.addWidget(self.btn_theme)

        # 2. Unified Account Button (opens modal with Edit, Switch, Logout)
        btn_label = f"  {self.current_user['username']}  " if self.current_user else "  Увійти  "
        self.btn_account = QPushButton(btn_label)
        self.btn_account.setObjectName("AccountBtn")
        self.btn_account.setIcon(get_icon("user", "#E86A33", 16))
        self.btn_account.setCursor(Qt.PointingHandCursor)
        self.btn_account.setToolTip("Керування акаунтом (редагування, зміна користувача, вихід)")
        self.btn_account.clicked.connect(self.open_account_dialog)
        c_layout.addWidget(self.btn_account)

        self.tabs.setCornerWidget(corner_box, Qt.TopRightCorner)
        main_layout.addWidget(self.tabs)

        # In-window centered authentication overlay (for login/registration when requested)
        self.auth_overlay = AuthOverlay(self.db, central_widget)
        self.auth_overlay.authenticated_signal.connect(self.on_user_authenticated)
        self.auth_overlay.closed_signal.connect(self.hide_auth_overlay)
        self.auth_overlay.hide()

        if not self.current_user:
            self.show_auth_overlay()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'auth_overlay') and self.auth_overlay:
            self.auth_overlay.setGeometry(self.centralWidget().rect())

    def show_auth_overlay(self):
        """Blur the background and display the centered registration/login card."""
        blur = QGraphicsBlurEffect(self)
        blur.setBlurRadius(16)
        self.tabs.setGraphicsEffect(blur)
        self.auth_overlay.setGeometry(self.centralWidget().rect())
        self.auth_overlay.reset_form()
        self.auth_overlay.set_theme(self.is_dark_theme)
        self.auth_overlay.show()
        self.auth_overlay.raise_()

    def hide_auth_overlay(self):
        """Remove the blur effect and reveal the main application cleanly."""
        self.tabs.setGraphicsEffect(None)
        self.auth_overlay.hide()

    def on_user_authenticated(self, user: Dict[str, Any]):
        """Handler when user logs in or registers successfully."""
        self.set_user(user)
        self.hide_auth_overlay()

    def open_account_dialog(self):
        """Open the consolidated Account Management Dialog, or prompt login if unauthenticated."""
        if not self.current_user:
            self.show_auth_overlay()
            return
        from src.ui.account_dialog import AccountDialog
        dialog = AccountDialog(self.db, self.current_user, self.is_dark_theme, self)
        dialog.user_updated_signal.connect(self.on_user_updated)
        dialog.user_switched_signal.connect(self.on_user_authenticated)
        dialog.user_logged_out_signal.connect(self.on_logout_clicked)
        dialog.exec()

    def on_user_updated(self, user: Dict[str, Any]):
        """Handler when user updates their username or profile."""
        self.current_user = user
        self.btn_account.setText(f"  {user['username']}  ")

    def toggle_theme(self):
        """Toggle between Dark and Light visual themes across the application."""
        self.is_dark_theme = not self.is_dark_theme
        if self.is_dark_theme:
            self.setStyleSheet(DARK_STYLESHEET)
            self.btn_theme.setIcon(get_icon("moon", "#F6AE2D", 18))
            self.tabs.setTabIcon(0, get_icon("scan", "#E86A33", 18))
            self.tabs.setTabIcon(1, get_icon("analytics", "#3A86FF", 18))
            self.tabs.setTabIcon(2, get_icon("history", "#F6AE2D", 18))
            self.btn_account.setIcon(get_icon("user", "#E86A33", 16))
        else:
            self.setStyleSheet(LIGHT_STYLESHEET)
            self.btn_theme.setIcon(get_icon("sun", "#E86A33", 18))
            self.tabs.setTabIcon(0, get_icon("scan", "#E86A33", 18))
            self.tabs.setTabIcon(1, get_icon("analytics", "#2563EB", 18))
            self.tabs.setTabIcon(2, get_icon("history", "#F59E0B", 18))
            self.btn_account.setIcon(get_icon("user", "#E86A33", 16))

        # Update child tabs
        self.scanner_tab.set_theme(self.is_dark_theme)
        self.analytics_tab.set_theme(self.is_dark_theme)
        self.history_tab.set_theme(self.is_dark_theme)
        if hasattr(self, 'auth_overlay') and self.auth_overlay:
            self.auth_overlay.set_theme(self.is_dark_theme)

    def set_user(self, user: Dict[str, Any]):
        """Update current active user across the application and refresh tabs."""
        self.current_user = user
        self.db.set_current_user(user['id'], user['username'])
        self.btn_account.setText(f"  {user['username']}  ")
        
        # Refresh tabs to show this user's data
        self.analytics_tab.refresh_data()
        self.history_tab.refresh_table()

    def on_logout_clicked(self):
        """Log out current user and show auth overlay."""
        self.current_user = None
        self.db.set_current_user(None, None)
        self.btn_account.setText("  Увійти  ")
        self.scanner_tab.on_clear_form()
        self.analytics_tab.refresh_data()
        self.history_tab.refresh_table()
        self.show_auth_overlay()

    def on_receipt_saved(self):
        self.analytics_tab.refresh_data()
        self.history_tab.refresh_table()

    def on_tab_changed(self, index: int):
        if index == 1:
            self.analytics_tab.refresh_data()
        elif index == 2:
            self.history_tab.refresh_table()
