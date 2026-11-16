# -*- coding: utf-8 -*-
"""
Authentication Overlay for Desktop Receipt Scanner.
Renders an in-window blurred backdrop with a sleek, centered Login/Registration card.
Supports Dark Obsidian & Pure Light Emerald FinTech themes.
"""
from typing import Optional, Dict, Any
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QTabWidget,
    QLabel, QLineEdit, QPushButton
)

from src.database.db_manager import DatabaseManager
from src.ui.theme import FONT_FAMILY


class AuthOverlay(QWidget):
    authenticated_signal = Signal(dict)
    closed_signal = Signal()

    def __init__(self, db_manager: DatabaseManager, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.db = db_manager
        self.authenticated_user: Optional[Dict[str, Any]] = None
        self.is_dark = True

        self.setAttribute(Qt.WA_StyledBackground, True)
        self.init_ui()
        self.set_theme(True)

    def set_theme(self, is_dark: bool):
        self.is_dark = is_dark
        if is_dark:
            qss = """
                * {
                    font-family: "__FONT_FAMILY__";
                }
                AuthOverlay {
                    background: qradialgradient(cx:0.5, cy:0.25, radius:0.85, fx:0.5, fy:0.2,
                        stop:0 rgba(30, 45, 74, 0.95),
                        stop:0.4 rgba(19, 30, 53, 0.97),
                        stop:0.8 rgba(13, 22, 39, 0.98),
                        stop:1 rgba(8, 14, 26, 0.99)
                    );
                }
                QFrame#AuthCard {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 rgba(28, 43, 75, 248),
                        stop:0.5 rgba(20, 31, 56, 250),
                        stop:1 rgba(13, 22, 40, 252)
                    );
                    border: 1.8px solid #2B426B;
                    border-top: 2.2px solid #4895EF;
                    border-radius: 24px;
                }
                QLabel#AuthTitle {
                    font-size: 22px;
                    font-weight: 800;
                    color: #F6AE2D;
                    letter-spacing: -0.3px;
                }
                QLabel#AuthSub {
                    font-size: 12.5px;
                    color: #A6BFDC;
                }
                QLineEdit {
                    background-color: rgba(14, 23, 41, 0.9);
                    color: #FAF5EC;
                    border: 1.5px solid #2B426B;
                    border-top: 1.8px solid #3D5B94;
                    border-radius: 14px;
                    padding: 8px 14px;
                    font-size: 13px;
                }
                QLineEdit:focus {
                    border: 2px solid #E86A33;
                    border-top: 2px solid #F6AE2D;
                    background-color: rgba(20, 32, 58, 0.95);
                }
                QTabWidget {
                    background: transparent;
                    border: none;
                }
                QTabWidget::pane {
                    border: none;
                    background: transparent;
                }
                QTabBar {
                    background: transparent;
                    border: none;
                }
                QTabBar::tab {
                    background-color: #182642;
                    color: #A6BFDC;
                    padding: 9px 22px;
                    margin-right: 6px;
                    border-radius: 18px;
                    font-weight: 700;
                    font-size: 13px;
                    border: 1.5px solid #2B426B;
                }
                QTabBar::tab:selected {
                    background-color: #E86A33;
                    color: #FFFFFF;
                    border: 1.5px solid #D3541E;
                    border-bottom: 4px solid #9A3412;
                    font-weight: 800;
                }
                QPushButton#PrimaryButton {
                    background-color: #2563EB;
                    color: #FFFFFF;
                    border: 2px solid #1D4ED8;
                    border-bottom: 5px solid #172554;
                    border-radius: 20px;
                    font-weight: 800;
                    font-size: 13.5px;
                    padding: 0 24px;
                    min-height: 40px;
                    max-height: 40px;
                }
                QPushButton#PrimaryButton:hover {
                    background-color: #3B82F6;
                    border-color: #2563EB;
                    border-bottom-color: #172554;
                }
                QPushButton#PrimaryButton:pressed {
                    border-bottom: 2px solid #172554;
                    padding-top: 3px;
                }
                QPushButton#GuestBtn {
                    color: #F6AE2D;
                    background: transparent;
                    border: none;
                    font-size: 12.5px;
                    font-weight: 600;
                }
                QPushButton#GuestBtn:hover {
                    color: #FAF5EC;
                    text-decoration: underline;
                }
            """
            self.setStyleSheet(qss.replace("__FONT_FAMILY__", FONT_FAMILY))
        else:
            qss = """
                * {
                    font-family: "__FONT_FAMILY__";
                }
                AuthOverlay {
                    background: qradialgradient(cx:0.5, cy:0.25, radius:0.85, fx:0.5, fy:0.2,
                        stop:0 rgba(255, 255, 255, 0.96),
                        stop:0.5 rgba(248, 250, 253, 0.97),
                        stop:1 rgba(241, 244, 250, 0.98)
                    );
                }
                QFrame#AuthCard {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 rgba(255, 255, 255, 252),
                        stop:0.6 rgba(250, 252, 255, 248),
                        stop:1 rgba(243, 247, 254, 252)
                    );
                    border: 1.8px solid #D2DCED;
                    border-top: 2.2px solid #F6AE2D;
                    border-radius: 24px;
                }
                QLabel#AuthTitle {
                    font-size: 22px;
                    font-weight: 800;
                    color: #E86A33;
                    letter-spacing: -0.3px;
                }
                QLabel#AuthSub {
                    font-size: 12.5px;
                    color: #5A749A;
                }
                QLineEdit {
                    background-color: #FFFFFF;
                    color: #1A283E;
                    border: 1.8px solid #D2DCED;
                    border-top: 2px solid #F6AE2D;
                    border-radius: 14px;
                    padding: 8px 14px;
                    font-size: 13px;
                }
                QLineEdit:focus {
                    border: 2px solid #E86A33;
                    border-top: 2px solid #F6AE2D;
                    background-color: #FFFEFA;
                }
                QTabWidget {
                    background: transparent;
                    border: none;
                }
                QTabWidget::pane {
                    border: none;
                    background: transparent;
                }
                QTabBar {
                    background: transparent;
                    border: none;
                }
                QTabBar::tab {
                    background-color: #EAF0FA;
                    color: #4B638A;
                    padding: 9px 22px;
                    margin-right: 6px;
                    border-radius: 18px;
                    font-weight: 700;
                    font-size: 13px;
                    border: 1.5px solid #D2DCED;
                }
                QTabBar::tab:selected {
                    background-color: #E86A33;
                    color: #FFFFFF;
                    border: 1.5px solid #D3541E;
                    border-bottom: 4px solid #9A3412;
                    font-weight: 800;
                }
                QPushButton#PrimaryButton {
                    background-color: #2563EB;
                    color: #FFFFFF;
                    border: 2px solid #1D4ED8;
                    border-bottom: 5px solid #172554;
                    border-radius: 20px;
                    font-weight: 800;
                    font-size: 13.5px;
                    padding: 0 24px;
                    min-height: 40px;
                    max-height: 40px;
                }
                QPushButton#PrimaryButton:hover {
                    background-color: #3B82F6;
                    border-color: #2563EB;
                    border-bottom-color: #172554;
                }
                QPushButton#PrimaryButton:pressed {
                    border-bottom: 2px solid #172554;
                    padding-top: 3px;
                }
                QPushButton#GuestBtn {
                    color: #E86A33;
                    background: transparent;
                    border: none;
                    font-size: 12.5px;
                    font-weight: 600;
                }
                QPushButton#GuestBtn:hover {
                    color: #1A283E;
                    text-decoration: underline;
                }
            """
            self.setStyleSheet(qss.replace("__FONT_FAMILY__", FONT_FAMILY))

    def init_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setAlignment(Qt.AlignCenter)

        # Centered Auth Card
        self.card = QFrame()
        self.card.setObjectName("AuthCard")
        self.card.setFixedWidth(440)
        self.card.setMinimumHeight(380)

        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(24, 22, 24, 20)
        card_layout.setSpacing(10)

        # Header Box
        header_frame = QFrame()
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(0, 0, 0, 4)
        header_layout.setSpacing(3)
        header_layout.setAlignment(Qt.AlignCenter)

        self.lbl_title = QLabel("ReceiptScanner AI")
        self.lbl_title.setObjectName("AuthTitle")
        self.lbl_title.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(self.lbl_title)

        self.lbl_sub = QLabel("Увійдіть для доступу до сканування та аналітики чеків")
        self.lbl_sub.setObjectName("AuthSub")
        self.lbl_sub.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(self.lbl_sub)

        card_layout.addWidget(header_frame)

        # Tabs for Login & Register
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(False)
        self.tab_login = QWidget()
        self.tab_register = QWidget()

        self.setup_login_tab()
        self.setup_register_tab()

        self.tabs.addTab(self.tab_login, "  Вхід  ")
        self.tabs.addTab(self.tab_register, "  Реєстрація  ")
        self.tabs.currentChanged.connect(self.on_tab_changed)
        card_layout.addWidget(self.tabs)

        outer_layout.addWidget(self.card)

    def on_tab_changed(self, index: int):
        if index == 0:
            self.card.setFixedHeight(390)
        else:
            self.card.setFixedHeight(490)

    def setup_login_tab(self):
        l = QVBoxLayout(self.tab_login)
        l.setContentsMargins(0, 10, 0, 0)
        l.setSpacing(10)

        self.login_user = QLineEdit()
        self.login_user.setPlaceholderText("Введіть ваш логін")
        self.login_user.setMinimumHeight(38)
        l.addWidget(self.login_user)

        self.login_pwd = QLineEdit()
        self.login_pwd.setEchoMode(QLineEdit.Password)
        self.login_pwd.setPlaceholderText("Пароль")
        self.login_pwd.setMinimumHeight(38)
        self.login_pwd.returnPressed.connect(self.handle_login)
        l.addWidget(self.login_pwd)

        self.login_err = QLabel("")
        self.login_err.setStyleSheet("color: #EF4444; font-size: 12px; font-weight: bold;")
        self.login_err.setVisible(False)
        l.addWidget(self.login_err)

        btn_login = QPushButton("Увійти в акаунт")
        btn_login.setObjectName("PrimaryButton")
        btn_login.setMinimumHeight(40)
        btn_login.setCursor(Qt.PointingHandCursor)
        btn_login.clicked.connect(self.handle_login)
        l.addWidget(btn_login)
        l.addStretch()

    def setup_register_tab(self):
        l = QVBoxLayout(self.tab_register)
        l.setContentsMargins(0, 8, 0, 0)
        l.setSpacing(8)

        self.reg_user = QLineEdit()
        self.reg_user.setPlaceholderText("Новий логін (від 3 символів)")
        self.reg_user.setMinimumHeight(34)
        l.addWidget(self.reg_user)

        self.reg_email = QLineEdit()
        self.reg_email.setPlaceholderText("Email (необов'язково)")
        self.reg_email.setMinimumHeight(34)
        l.addWidget(self.reg_email)

        self.reg_pwd = QLineEdit()
        self.reg_pwd.setEchoMode(QLineEdit.Password)
        self.reg_pwd.setPlaceholderText("Пароль (від 4 символів)")
        self.reg_pwd.setMinimumHeight(34)
        l.addWidget(self.reg_pwd)

        self.reg_pwd_confirm = QLineEdit()
        self.reg_pwd_confirm.setEchoMode(QLineEdit.Password)
        self.reg_pwd_confirm.setPlaceholderText("Повторіть пароль")
        self.reg_pwd_confirm.setMinimumHeight(34)
        self.reg_pwd_confirm.returnPressed.connect(self.handle_register)
        l.addWidget(self.reg_pwd_confirm)

        self.reg_err = QLabel("")
        self.reg_err.setStyleSheet("color: #EF4444; font-size: 12px; font-weight: bold;")
        self.reg_err.setVisible(False)
        l.addWidget(self.reg_err)

        btn_reg = QPushButton("Створити новий акаунт")
        btn_reg.setObjectName("PrimaryButton")
        btn_reg.setMinimumHeight(38)
        btn_reg.setCursor(Qt.PointingHandCursor)
        btn_reg.clicked.connect(self.handle_register)
        l.addWidget(btn_reg)
        l.addStretch()

    def handle_login(self):
        username = self.login_user.text().strip()
        pwd = self.login_pwd.text()

        if not username or not pwd:
            self.show_login_error("Введіть логін та пароль")
            return

        user = self.db.verify_user(username, pwd)
        if user:
            self.authenticated_user = user
            self.authenticated_signal.emit(user)
        else:
            self.show_login_error("Невірний логін або пароль")

    def handle_register(self):
        username = self.reg_user.text().strip()
        email = self.reg_email.text().strip()
        pwd = self.reg_pwd.text()
        pwd_confirm = self.reg_pwd_confirm.text()

        if not username or not pwd:
            self.show_reg_error("Заповніть усі обов'язкові поля")
            return

        if pwd != pwd_confirm:
            self.show_reg_error("Введені паролі не збігаються")
            return

        success, msg, user_id = self.db.register_user(username, pwd, email)
        if success and user_id:
            user = {'id': user_id, 'username': username, 'email': email}
            self.authenticated_user = user
            self.authenticated_signal.emit(user)
        else:
            self.show_reg_error(msg)

    def show_login_error(self, msg: str):
        self.login_err.setText(msg)
        self.login_err.setVisible(True)

    def show_reg_error(self, msg: str):
        self.reg_err.setText(msg)
        self.reg_err.setVisible(True)

    def reset_form(self):
        self.login_user.clear()
        self.login_pwd.clear()
        self.login_err.setVisible(False)
        self.reg_user.clear()
        self.reg_email.clear()
        self.reg_pwd.clear()
        self.reg_pwd_confirm.clear()
        self.reg_err.setVisible(False)
        self.tabs.setCurrentIndex(0)
        self.card.setFixedHeight(340)

    def on_guest_clicked(self):
        self.closed_signal.emit()
