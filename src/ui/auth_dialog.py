# -*- coding: utf-8 -*-
"""
Authentication Dialog for Desktop Receipt Scanner.
Provides Login and Registration with SQLite user management and persistent styling.
"""
from typing import Optional, Dict, Any
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QTabWidget,
    QLabel, QLineEdit, QPushButton, QFrame
)

from src.database.db_manager import DatabaseManager
from src.ui.theme import DARK_STYLESHEET
from src.ui.message_box import CustomMessageBox

class AuthDialog(QDialog):
    def __init__(self, db_manager: DatabaseManager, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.db = db_manager
        self.authenticated_user: Optional[Dict[str, Any]] = None

        self.setWindowTitle("Авторизація | ReceiptScanner AI")
        self.resize(440, 480)
        self.setModal(True)
        self.setStyleSheet(DARK_STYLESHEET)

        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        # Header Box
        header_frame = QFrame()
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(0, 0, 0, 10)
        header_layout.setAlignment(Qt.AlignCenter)

        lbl_logo = QLabel("")
        lbl_logo.setStyleSheet("font-size: 38px; margin-bottom: 4px;")
        lbl_logo.setAlignment(Qt.AlignCenter)
        # header_layout.addWidget(lbl_logo)

        lbl_title = QLabel("ReceiptScanner AI")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 800; color: #FF2A85;")
        lbl_title.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(lbl_title)

        lbl_sub = QLabel("Увійдіть в обліковий запис або зареєструйтесь,\nщоб отримати доступ до сканування чеків та аналітики")
        lbl_sub.setStyleSheet("font-size: 12px; color: #94A3B8;")
        lbl_sub.setAlignment(Qt.AlignCenter)
        lbl_sub.setWordWrap(True)
        header_layout.addWidget(lbl_sub)

        layout.addWidget(header_frame)

        # Tabs for Login & Register
        self.tabs = QTabWidget()
        self.tab_login = QWidget()
        self.tab_register = QWidget()

        self.setup_login_tab()
        self.setup_register_tab()

        self.tabs.addTab(self.tab_login, "Вхід")
        self.tabs.addTab(self.tab_register, "Реєстрація")
        layout.addWidget(self.tabs)

    def setup_login_tab(self):
        l = QVBoxLayout(self.tab_login)
        l.setContentsMargins(12, 16, 12, 12)
        l.setSpacing(10)

        # Username
        l.addWidget(QLabel("Ім'я користувача (Логін):"))
        self.login_user = QLineEdit()
        self.login_user.setPlaceholderText("Введіть ваш логін")
        l.addWidget(self.login_user)

        # Password
        l.addWidget(QLabel("Пароль:"))
        self.login_pwd = QLineEdit()
        self.login_pwd.setEchoMode(QLineEdit.Password)
        self.login_pwd.setPlaceholderText("Введіть ваш пароль")
        self.login_pwd.returnPressed.connect(self.handle_login)
        l.addWidget(self.login_pwd)

        # Error label
        self.login_err = QLabel("")
        self.login_err.setStyleSheet("color: #E63946; font-size: 12px; font-weight: bold;")
        self.login_err.setVisible(False)
        l.addWidget(self.login_err)

        l.addSpacing(6)

        # Login button
        btn_login = QPushButton("Увійти в акаунт")
        btn_login.setObjectName("PrimaryButton")
        btn_login.setMinimumHeight(38)
        btn_login.clicked.connect(self.handle_login)
        l.addWidget(btn_login)

        l.addStretch()

    def setup_register_tab(self):
        l = QVBoxLayout(self.tab_register)
        l.setContentsMargins(12, 16, 12, 12)
        l.setSpacing(8)

        # Username
        l.addWidget(QLabel("Бажаний логін:"))
        self.reg_user = QLineEdit()
        self.reg_user.setPlaceholderText("Від 3 символів")
        l.addWidget(self.reg_user)

        # Email
        l.addWidget(QLabel("Email (необов'язково):"))
        self.reg_email = QLineEdit()
        self.reg_email.setPlaceholderText("example@gmail.com")
        l.addWidget(self.reg_email)

        # Password
        l.addWidget(QLabel("Пароль:"))
        self.reg_pwd = QLineEdit()
        self.reg_pwd.setEchoMode(QLineEdit.Password)
        self.reg_pwd.setPlaceholderText("Від 4 символів")
        l.addWidget(self.reg_pwd)

        # Confirm Password
        l.addWidget(QLabel("Повторіть пароль:"))
        self.reg_pwd_confirm = QLineEdit()
        self.reg_pwd_confirm.setEchoMode(QLineEdit.Password)
        self.reg_pwd_confirm.setPlaceholderText("Повторіть пароль")
        self.reg_pwd_confirm.returnPressed.connect(self.handle_register)
        l.addWidget(self.reg_pwd_confirm)

        # Error label
        self.reg_err = QLabel("")
        self.reg_err.setStyleSheet("color: #E63946; font-size: 12px; font-weight: bold;")
        self.reg_err.setVisible(False)
        l.addWidget(self.reg_err)

        l.addSpacing(6)

        # Register button
        btn_reg = QPushButton("Створити новий акаунт")
        btn_reg.setObjectName("PrimaryButton")
        btn_reg.setMinimumHeight(38)
        btn_reg.clicked.connect(self.handle_register)
        l.addWidget(btn_reg)

        l.addStretch()

    def handle_login(self):
        username = self.login_user.text().strip()
        pwd = self.login_pwd.text()

        if not username or not pwd:
            self.show_login_error("Будь ласка, введіть логін та пароль")
            return

        user = self.db.verify_user(username, pwd)
        if user:
            self.authenticated_user = user
            self.db.set_current_user(user['id'], user['username'])
            self.accept()
        else:
            self.show_login_error("Невірний логін або пароль")

    def handle_register(self):
        username = self.reg_user.text().strip()
        email = self.reg_email.text().strip()
        pwd = self.reg_pwd.text()
        pwd_confirm = self.reg_pwd_confirm.text()

        if not username or not pwd:
            self.show_reg_error("Заповніть обов'язкові поля (логін та пароль)")
            return

        if pwd != pwd_confirm:
            self.show_reg_error("Паролі не співпадають!")
            return

        success, msg, user_id = self.db.register_user(username, pwd, email)
        if success and user_id:
            user = self.db.get_user_by_id(user_id)
            self.authenticated_user = user
            self.db.set_current_user(user_id, username)
            CustomMessageBox.information(self, "Успіх", f"Користувача «{username}» успішно зареєстровано!")
            self.accept()
        else:
            self.show_reg_error(msg)

    def show_login_error(self, text: str):
        self.login_err.setText(text)
        self.login_err.setVisible(True)

    def show_reg_error(self, text: str):
        self.reg_err.setText(text)
        self.reg_err.setVisible(True)
