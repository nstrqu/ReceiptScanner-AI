# -*- coding: utf-8 -*-
"""
Modern Profile & Account Management Modal for ReceiptScanner AI.
Features:
  - Frameless modern card dialog with subtle drop shadow (no black OS title bar).
  - Clean window header with user avatar, credentials, and circular close button.
  - Sleek modern segmented navigation tabs.
  - Two-column stacked form inputs with crisp typography and antialiasing.
  - Interactive account cards switcher list with one-click user selection and password prompt.
  - In-modal user registration with instant account activation.
  - Refined logout action with proper vector icon.
  - Draggable window header for natural desktop movement.
  - Dynamic system font integration (Segoe UI Variable Text / Segoe UI / Roboto).
  - Cohesive Dark Obsidian & Crisp Slate Snow themes with Emerald FinTech accents.
"""
from typing import Dict, Any, Optional
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QKeyEvent, QMouseEvent
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget,
    QLabel, QLineEdit, QPushButton, QFrame,
    QScrollArea, QGraphicsDropShadowEffect
)

from src.database.db_manager import DatabaseManager
from src.ui.icons import get_icon
from src.ui.theme import FONT_FAMILY
from src.ui.message_box import CustomMessageBox


class AccountDialog(QDialog):
    user_updated_signal = Signal(dict)
    user_switched_signal = Signal(dict)
    user_logged_out_signal = Signal()

    def __init__(self, db: DatabaseManager, current_user: Dict[str, Any], is_dark: bool = True, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.db = db
        self.current_user = dict(current_user)
        self.is_dark = is_dark
        self.target_switch_user: Optional[Dict[str, Any]] = None
        self._drag_pos = None

        # Frameless window configuration to eliminate the OS black title bar
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setFixedSize(510, 590)

        self.init_ui()
        self.apply_theme()

    def init_ui(self):
        # Outer layout around the card to provide margins for the drop shadow
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(10, 10, 10, 10)

        # Main Card container with rounded corners and shadow
        self.modal_card = QFrame()
        self.modal_card.setObjectName("ModalCard")
        self.modal_card.setAttribute(Qt.WA_StyledBackground, True)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setOffset(0, 6)
        shadow.setColor(QColor(0, 0, 0, 140 if self.is_dark else 40))
        self.modal_card.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(self.modal_card)
        card_layout.setContentsMargins(18, 16, 18, 16)
        card_layout.setSpacing(12)

        # -------------------------------------------------------------
        # 1. PROFILE HEADER ROW (Avatar + Name/Email + Close X button)
        # -------------------------------------------------------------
        header_row = QHBoxLayout()
        header_row.setSpacing(12)

        uname = self.current_user.get('username', 'U')
        self.lbl_avatar = QLabel(uname[:1].upper() if uname else 'U')
        self.lbl_avatar.setObjectName("Avatar")
        self.lbl_avatar.setFixedSize(44, 44)
        self.lbl_avatar.setAlignment(Qt.AlignCenter)
        header_row.addWidget(self.lbl_avatar)

        v_user = QVBoxLayout()
        v_user.setSpacing(2)
        self.lbl_name = QLabel(uname)
        self.lbl_name.setObjectName("HeroTitle")
        v_user.addWidget(self.lbl_name)

        user_info = self.db.get_user_by_id(self.current_user.get('id', 0)) or {}
        email_str = user_info.get('email') or 'Обліковий запис'
        self.lbl_sub = QLabel(email_str)
        self.lbl_sub.setObjectName("HeroSub")
        v_user.addWidget(self.lbl_sub)
        header_row.addLayout(v_user, 1)

        # Clean circular close button in top right corner
        self.btn_x = QPushButton()
        self.btn_x.setObjectName("CloseXBtn")
        self.btn_x.setIcon(get_icon("close", "#94A3B8" if self.is_dark else "#64748B", 14))
        self.btn_x.setFixedSize(30, 30)
        self.btn_x.setCursor(Qt.PointingHandCursor)
        self.btn_x.setToolTip("Закрити вікно (Esc)")
        self.btn_x.clicked.connect(self.accept)
        header_row.addWidget(self.btn_x)

        card_layout.addLayout(header_row)

        # -------------------------------------------------------------
        # 2. SEGMENTED NAVIGATION BAR
        # -------------------------------------------------------------
        self.nav_card = QFrame()
        self.nav_card.setObjectName("NavContainer")
        self.nav_card.setAttribute(Qt.WA_StyledBackground, True)
        nav_layout = QHBoxLayout(self.nav_card)
        nav_layout.setContentsMargins(4, 4, 4, 4)
        nav_layout.setSpacing(4)

        self.nav_btns = []
        tab_defs = [
            ("Редагування", "user"),
            ("Зміна акаунта", "switch"),
            ("Новий акаунт", "plus")
        ]

        for idx, (title, icon_name) in enumerate(tab_defs):
            btn = QPushButton(f"  {title}")
            btn.setObjectName("NavActive" if idx == 0 else "NavInactive")
            color = "#FFFFFF" if idx == 0 else ("#94A3B8" if self.is_dark else "#64748B")
            btn.setIcon(get_icon(icon_name, color, 14))
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _, i=idx: self.switch_view(i))
            nav_layout.addWidget(btn)
            self.nav_btns.append(btn)

        card_layout.addWidget(self.nav_card)

        # -------------------------------------------------------------
        # 3. STACKED TAB PAGES
        # -------------------------------------------------------------
        self.stack = QStackedWidget()

        # Tab 0: Edit Profile
        self.page_profile = QWidget()
        self.setup_profile_page()
        self.stack.addWidget(self.page_profile)

        # Tab 1: Switch Account
        self.page_switch = QWidget()
        self.setup_switch_page()
        self.stack.addWidget(self.page_switch)

        # Tab 2: Register New
        self.page_register = QWidget()
        self.setup_register_page()
        self.stack.addWidget(self.page_register)

        card_layout.addWidget(self.stack, 1)

        # -------------------------------------------------------------
        # 4. MODAL FOOTER
        # -------------------------------------------------------------
        footer = QHBoxLayout()
        footer.setContentsMargins(2, 2, 2, 0)

        self.btn_logout = QPushButton("  Вийти з акаунта")
        self.btn_logout.setObjectName("DangerBtn")
        self.btn_logout.setIcon(get_icon("logout", "#FFFFFF", 14))
        self.btn_logout.setCursor(Qt.PointingHandCursor)
        self.btn_logout.clicked.connect(self.on_logout_clicked)
        footer.addWidget(self.btn_logout)

        footer.addStretch()

        self.btn_close = QPushButton("Закрити")
        self.btn_close.setObjectName("CloseBtn")
        self.btn_close.setCursor(Qt.PointingHandCursor)
        self.btn_close.setMinimumHeight(32)
        self.btn_close.clicked.connect(self.accept)
        footer.addWidget(self.btn_close)

        card_layout.addLayout(footer)

        outer_layout.addWidget(self.modal_card)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() == Qt.LeftButton and self._drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent):
        self._drag_pos = None

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key_Escape:
            self.accept()
        else:
            super().keyPressEvent(event)

    def switch_view(self, index: int):
        self.stack.setCurrentIndex(index)
        icons = ["user", "switch", "plus"]
        for i, btn in enumerate(self.nav_btns):
            if i == index:
                btn.setObjectName("NavActive")
                btn.setIcon(get_icon(icons[i], "#FFFFFF", 14))
            else:
                btn.setObjectName("NavInactive")
                inactive_color = "#94A3B8" if self.is_dark else "#64748B"
                btn.setIcon(get_icon(icons[i], inactive_color, 14))
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        if index == 1:
            self.refresh_switch_accounts_list()

    # -----------------------------------------------------------------
    # PAGE 1: EDIT PROFILE & PASSWORD
    # -----------------------------------------------------------------
    def setup_profile_page(self):
        layout = QVBoxLayout(self.page_profile)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        card = QFrame()
        card.setObjectName("FormCard")
        card.setAttribute(Qt.WA_StyledBackground, True)
        f_layout = QVBoxLayout(card)
        f_layout.setContentsMargins(16, 14, 16, 14)
        f_layout.setSpacing(9)

        # Section 1: User Info
        lbl_sec1 = QLabel("ОСНОВНА ІНФОРМАЦІЯ")
        lbl_sec1.setObjectName("SectionHeader")
        f_layout.addWidget(lbl_sec1)

        h_row1 = QHBoxLayout()
        h_row1.setSpacing(10)

        v1 = QVBoxLayout()
        v1.setSpacing(3)
        v1.addWidget(QLabel("Ім'я (логін):"))
        self.in_username = QLineEdit(self.current_user.get('username', ''))
        self.in_username.setMinimumHeight(32)
        v1.addWidget(self.in_username)
        h_row1.addLayout(v1, 1)

        v2 = QVBoxLayout()
        v2.setSpacing(3)
        v2.addWidget(QLabel("Email:"))
        uinfo = self.db.get_user_by_id(self.current_user.get('id', 0)) or {}
        self.in_email = QLineEdit(uinfo.get('email', ''))
        self.in_email.setPlaceholderText("yourname@domain.com")
        self.in_email.setMinimumHeight(32)
        v2.addWidget(self.in_email)
        h_row1.addLayout(v2, 1)

        f_layout.addLayout(h_row1)

        f_layout.addSpacing(3)

        # Section 2: Password Change
        lbl_sec2 = QLabel("БЕЗПЕКА ТА ПАРОЛЬ  (залиште порожнім, якщо не змінюєте)")
        lbl_sec2.setObjectName("SectionHeader")
        f_layout.addWidget(lbl_sec2)

        f_layout.addWidget(QLabel("Поточний пароль:"))
        self.in_old_pwd = QLineEdit()
        self.in_old_pwd.setEchoMode(QLineEdit.Password)
        self.in_old_pwd.setPlaceholderText("Введіть для підтвердження змін")
        self.in_old_pwd.setMinimumHeight(32)
        f_layout.addWidget(self.in_old_pwd)

        h_row2 = QHBoxLayout()
        h_row2.setSpacing(10)

        vp1 = QVBoxLayout()
        vp1.setSpacing(3)
        vp1.addWidget(QLabel("Новий пароль:"))
        self.in_new_pwd = QLineEdit()
        self.in_new_pwd.setEchoMode(QLineEdit.Password)
        self.in_new_pwd.setPlaceholderText("від 4 символів")
        self.in_new_pwd.setMinimumHeight(32)
        vp1.addWidget(self.in_new_pwd)
        h_row2.addLayout(vp1, 1)

        vp2 = QVBoxLayout()
        vp2.setSpacing(3)
        vp2.addWidget(QLabel("Повтор пароля:"))
        self.in_conf_pwd = QLineEdit()
        self.in_conf_pwd.setEchoMode(QLineEdit.Password)
        self.in_conf_pwd.setPlaceholderText("повторіть пароль")
        self.in_conf_pwd.setMinimumHeight(32)
        vp2.addWidget(self.in_conf_pwd)
        h_row2.addLayout(vp2, 1)

        f_layout.addLayout(h_row2)

        # Status Message Label
        self.lbl_profile_status = QLabel("")
        self.lbl_profile_status.setObjectName("StatusMessage")
        self.lbl_profile_status.setVisible(False)
        f_layout.addWidget(self.lbl_profile_status)

        f_layout.addSpacing(4)

        # Save Button
        self.btn_save_profile = QPushButton("  Зберегти зміни")
        self.btn_save_profile.setObjectName("PrimaryBtn")
        self.btn_save_profile.setMinimumHeight(34)
        self.btn_save_profile.setIcon(get_icon("check", "#FFFFFF", 14))
        self.btn_save_profile.setCursor(Qt.PointingHandCursor)
        self.btn_save_profile.clicked.connect(self.on_save_profile)
        f_layout.addWidget(self.btn_save_profile)

        layout.addWidget(card)
        layout.addStretch()

    def on_save_profile(self):
        user_id = self.current_user.get('id', 0)
        new_username = self.in_username.text().strip()
        new_email = self.in_email.text().strip()
        old_pwd = self.in_old_pwd.text()
        new_pwd = self.in_new_pwd.text()
        conf_pwd = self.in_conf_pwd.text()

        if not new_username:
            self.show_profile_status("Логін не може бути порожнім!", is_error=True)
            return

        # 1. Update basic profile info
        success, msg = self.db.update_user_profile(user_id, new_username, new_email)
        if not success:
            self.show_profile_status(msg, is_error=True)
            return

        # 2. Update password if requested
        if new_pwd or old_pwd:
            if not old_pwd:
                self.show_profile_status("Введіть поточний пароль для збереження нового!", is_error=True)
                return
            if len(new_pwd) < 4:
                self.show_profile_status("Новий пароль повинен містити щонайменше 4 символи!", is_error=True)
                return
            if new_pwd != conf_pwd:
                self.show_profile_status("Новий пароль та підтвердження не співпадають!", is_error=True)
                return

            p_success, p_msg = self.db.update_user_password(user_id, old_pwd, new_pwd)
            if not p_success:
                self.show_profile_status(p_msg, is_error=True)
                return

        # Refresh in-memory current_user
        updated_user = self.db.get_user_by_id(user_id)
        if updated_user:
            self.current_user = updated_user
            self.lbl_name.setText(updated_user['username'])
            self.lbl_avatar.setText(updated_user['username'][:1].upper())
            em = updated_user.get('email') or 'Email не вказано'
            self.lbl_sub.setText(f"{em}  •  ID #{user_id}")
            self.user_updated_signal.emit(updated_user)

        self.in_old_pwd.clear()
        self.in_new_pwd.clear()
        self.in_conf_pwd.clear()
        self.show_profile_status("Профіль успішно оновлено!", is_error=False)

    def show_profile_status(self, text: str, is_error: bool = False):
        color = "#EF4444" if is_error else ("#FF5Caa" if self.is_dark else "#FF4D8D")
        self.lbl_profile_status.setStyleSheet(f"color: {color}; font-weight: 600; font-size: 12px; margin-top: 2px;")
        self.lbl_profile_status.setText(text)
        self.lbl_profile_status.setVisible(True)

    # -----------------------------------------------------------------
    # PAGE 2: SWITCH ACCOUNT (Cards List with Inline Password Prompt)
    # -----------------------------------------------------------------
    def setup_switch_page(self):
        layout = QVBoxLayout(self.page_switch)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        card = QFrame()
        card.setObjectName("FormCard")
        card.setAttribute(Qt.WA_StyledBackground, True)
        f_layout = QVBoxLayout(card)
        f_layout.setContentsMargins(16, 14, 16, 14)
        f_layout.setSpacing(10)

        lbl_sec = QLabel("ДОСТУПНІ ОБЛІКОВІ ЗАПИСИ")
        lbl_sec.setObjectName("SectionHeader")
        f_layout.addWidget(lbl_sec)

        # Scroll area for account cards
        self.scroll_accounts = QScrollArea()
        self.scroll_accounts.setWidgetResizable(True)
        self.scroll_accounts.setFrameShape(QFrame.NoFrame)
        self.scroll_accounts.setStyleSheet("background: transparent; border: none;")

        self.box_accounts = QWidget()
        self.box_accounts.setAttribute(Qt.WA_StyledBackground, True)
        self.box_accounts.setStyleSheet("background: transparent;")
        self.layout_accounts = QVBoxLayout(self.box_accounts)
        self.layout_accounts.setContentsMargins(0, 0, 0, 0)
        self.layout_accounts.setSpacing(8)
        self.scroll_accounts.setWidget(self.box_accounts)
        f_layout.addWidget(self.scroll_accounts, 1)

        # Inline Password Prompt Card
        self.switch_pwd_card = QFrame()
        self.switch_pwd_card.setObjectName("AccountItemActive")
        self.switch_pwd_card.setAttribute(Qt.WA_StyledBackground, True)
        sp_layout = QVBoxLayout(self.switch_pwd_card)
        sp_layout.setContentsMargins(12, 10, 12, 10)
        sp_layout.setSpacing(6)

        self.lbl_switch_target = QLabel("Введіть пароль для входу:")
        self.lbl_switch_target.setStyleSheet("font-weight: 600; font-size: 12px;")
        sp_layout.addWidget(self.lbl_switch_target)

        h_in = QHBoxLayout()
        self.edit_switch_pwd = QLineEdit()
        self.edit_switch_pwd.setEchoMode(QLineEdit.Password)
        self.edit_switch_pwd.setPlaceholderText("Пароль вибраного акаунта")
        self.edit_switch_pwd.setMinimumHeight(34)
        self.edit_switch_pwd.returnPressed.connect(self.on_confirm_switch_login)
        h_in.addWidget(self.edit_switch_pwd, 1)

        self.btn_confirm_switch = QPushButton("Увійти")
        self.btn_confirm_switch.setObjectName("PrimaryBtn")
        self.btn_confirm_switch.setMinimumHeight(34)
        self.btn_confirm_switch.setMinimumWidth(80)
        self.btn_confirm_switch.setCursor(Qt.PointingHandCursor)
        self.btn_confirm_switch.clicked.connect(self.on_confirm_switch_login)
        h_in.addWidget(self.btn_confirm_switch)
        sp_layout.addLayout(h_in)

        self.lbl_switch_error = QLabel("")
        self.lbl_switch_error.setStyleSheet("color: #EF4444; font-size: 11.5px; font-weight: 600;")
        self.lbl_switch_error.setVisible(False)
        sp_layout.addWidget(self.lbl_switch_error)

        self.switch_pwd_card.setVisible(False)
        f_layout.addWidget(self.switch_pwd_card)

        layout.addWidget(card)
        self.refresh_switch_accounts_list()

    def refresh_switch_accounts_list(self):
        # Clear existing cards immediately
        while self.layout_accounts.count():
            item = self.layout_accounts.takeAt(0)
            w = item.widget()
            if w:
                w.setParent(None)
                w.deleteLater()

        users = self.db.get_all_users()
        cur_id = self.current_user.get('id')

        for u in users:
            is_active = (u['id'] == cur_id)
            item = QFrame()
            item.setAttribute(Qt.WA_StyledBackground, True)
            if self.is_dark:
                if is_active:
                    item.setStyleSheet("background: rgba(232, 106, 51, 0.15); border: 1.5px solid #E86A33; border-radius: 16px;")
                else:
                    item.setStyleSheet("background: #142036; border: 1.5px solid #2B426B; border-radius: 16px;")
            else:
                if is_active:
                    item.setStyleSheet("background: rgba(232, 106, 51, 0.12); border: 1.5px solid #E86A33; border-radius: 16px;")
                else:
                    item.setStyleSheet("background: #F1F4FA; border: 1.5px solid #CAD7EC; border-radius: 16px;")

            it_l = QHBoxLayout(item)
            it_l.setContentsMargins(12, 10, 12, 10)
            it_l.setSpacing(12)

            av = QLabel(u['username'][:1].upper())
            av.setFixedSize(38, 38)
            av.setAlignment(Qt.AlignCenter)
            av.setAttribute(Qt.WA_StyledBackground, True)
            if self.is_dark:
                if is_active:
                    av.setStyleSheet("background-color: #E86A33; color: #FFFFFF; font-weight: 800; font-size: 14px; border-radius: 19px; border: 1.5px solid #D3541E;")
                else:
                    av.setStyleSheet("background-color: #182642; color: #D6E3F8; font-weight: 700; font-size: 14px; border-radius: 19px; border: 1.5px solid #2B426B;")
            else:
                if is_active:
                    av.setStyleSheet("background-color: #E86A33; color: #FFFFFF; font-weight: 800; font-size: 14px; border-radius: 19px; border: 1.5px solid #D3541E;")
                else:
                    av.setStyleSheet("background-color: #F1F4FA; color: #4B638A; font-weight: 700; font-size: 14px; border-radius: 19px; border: 1.5px solid #CAD7EC;")
            it_l.addWidget(av)

            v = QVBoxLayout()
            v.setSpacing(1)
            name_lbl = QLabel(u['username'])
            name_lbl.setStyleSheet("font-weight: 700; font-size: 13.5px; background: transparent; border: none;")
            v.addWidget(name_lbl)

            em_text = u.get('email') or "Без email"
            sub_lbl = QLabel(em_text)
            sub_color = "#A6BFDC" if self.is_dark else "#5A749A"
            sub_lbl.setStyleSheet(f"font-size: 11.5px; color: {sub_color}; background: transparent; border: none;")
            v.addWidget(sub_lbl)
            it_l.addLayout(v, 1)

            if is_active:
                badge = QLabel("✦ Поточний")
                badge.setAttribute(Qt.WA_StyledBackground, True)
                if self.is_dark:
                    badge.setStyleSheet("background-color: rgba(232, 106, 51, 0.2); color: #F6AE2D; font-size: 11px; font-weight: 800; padding: 4px 12px; border-radius: 14px; border: 1px solid rgba(246, 174, 45, 0.5);")
                else:
                    badge.setStyleSheet("background-color: rgba(232, 106, 51, 0.12); color: #E86A33; font-size: 11px; font-weight: 800; padding: 4px 12px; border-radius: 14px; border: 1px solid rgba(232, 106, 51, 0.35);")
                it_l.addWidget(badge)
            else:
                btn_p = QPushButton("Вибрати")
                btn_p.setCursor(Qt.PointingHandCursor)
                if self.is_dark:
                    btn_p.setStyleSheet("background-color: #182642; color: #FAF5EC; font-size: 12px; font-weight: 700; padding: 6px 16px; border-radius: 16px; border: 1.5px solid #2B426B;")
                else:
                    btn_p.setStyleSheet("background-color: #F1F4FA; color: #1A283E; font-size: 12px; font-weight: 700; padding: 6px 16px; border-radius: 16px; border: 1.5px solid #CAD7EC;")
                btn_p.clicked.connect(lambda _, user=u: self.on_select_account_for_switch(user))
                it_l.addWidget(btn_p)

            self.layout_accounts.addWidget(item)

        self.layout_accounts.addStretch()

    def on_select_account_for_switch(self, user: Dict[str, Any]):
        self.target_switch_user = user
        self.lbl_switch_target.setText(f"Введіть пароль для входу як «{user['username']}»:")
        self.edit_switch_pwd.clear()
        self.lbl_switch_error.setVisible(False)
        self.switch_pwd_card.setVisible(True)
        self.edit_switch_pwd.setFocus()

    def on_confirm_switch_login(self):
        if not self.target_switch_user:
            return
        pwd = self.edit_switch_pwd.text()
        if not pwd:
            self.lbl_switch_error.setText("Введіть пароль")
            self.lbl_switch_error.setVisible(True)
            return

        verified = self.db.verify_user(self.target_switch_user['username'], pwd)
        if verified:
            self.current_user = verified
            self.db.set_current_user(verified['id'], verified['username'])
            self.user_switched_signal.emit(verified)
            self.accept()
        else:
            self.lbl_switch_error.setText("Невірний пароль для цього акаунта")
            self.lbl_switch_error.setVisible(True)

    # -----------------------------------------------------------------
    # PAGE 3: REGISTER NEW ACCOUNT
    # -----------------------------------------------------------------
    def setup_register_page(self):
        layout = QVBoxLayout(self.page_register)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        card = QFrame()
        card.setObjectName("FormCard")
        card.setAttribute(Qt.WA_StyledBackground, True)
        f_layout = QVBoxLayout(card)
        f_layout.setContentsMargins(16, 14, 16, 14)
        f_layout.setSpacing(9)

        lbl_sec = QLabel("СТВОРЕННЯ НОВОГО ОБЛІКОВОГО ЗАПИСУ")
        lbl_sec.setObjectName("SectionHeader")
        f_layout.addWidget(lbl_sec)

        h_row = QHBoxLayout()
        h_row.setSpacing(10)

        v1 = QVBoxLayout()
        v1.setSpacing(3)
        v1.addWidget(QLabel("Новий логін:"))
        self.reg_user = QLineEdit()
        self.reg_user.setPlaceholderText("Від 3 символів")
        self.reg_user.setMinimumHeight(32)
        v1.addWidget(self.reg_user)
        h_row.addLayout(v1, 1)

        v2 = QVBoxLayout()
        v2.setSpacing(3)
        v2.addWidget(QLabel("Email (необов'язково):"))
        self.reg_email = QLineEdit()
        self.reg_email.setPlaceholderText("example@gmail.com")
        self.reg_email.setMinimumHeight(32)
        v2.addWidget(self.reg_email)
        h_row.addLayout(v2, 1)

        f_layout.addLayout(h_row)

        h_pwd = QHBoxLayout()
        h_pwd.setSpacing(10)

        vp1 = QVBoxLayout()
        vp1.setSpacing(3)
        vp1.addWidget(QLabel("Пароль:"))
        self.reg_pwd = QLineEdit()
        self.reg_pwd.setEchoMode(QLineEdit.Password)
        self.reg_pwd.setPlaceholderText("Від 4 символів")
        self.reg_pwd.setMinimumHeight(32)
        vp1.addWidget(self.reg_pwd)
        h_pwd.addLayout(vp1, 1)

        vp2 = QVBoxLayout()
        vp2.setSpacing(3)
        vp2.addWidget(QLabel("Повтор пароля:"))
        self.reg_conf = QLineEdit()
        self.reg_conf.setEchoMode(QLineEdit.Password)
        self.reg_conf.setPlaceholderText("Повторіть пароль")
        self.reg_conf.setMinimumHeight(32)
        vp2.addWidget(self.reg_conf)
        h_pwd.addLayout(vp2, 1)

        f_layout.addLayout(h_pwd)

        self.lbl_reg_error = QLabel("")
        self.lbl_reg_error.setStyleSheet("color: #EF4444; font-size: 11.5px; font-weight: 600;")
        self.lbl_reg_error.setVisible(False)
        f_layout.addWidget(self.lbl_reg_error)

        f_layout.addSpacing(4)

        btn_reg = QPushButton("  Зареєструвати новий акаунт")
        btn_reg.setObjectName("PrimaryBtn")
        btn_reg.setMinimumHeight(34)
        btn_reg.setIcon(get_icon("plus", "#FFFFFF", 14))
        btn_reg.setCursor(Qt.PointingHandCursor)
        btn_reg.clicked.connect(self.on_register_account)
        f_layout.addWidget(btn_reg)

        layout.addWidget(card)
        layout.addStretch()

    def on_register_account(self):
        username = self.reg_user.text().strip()
        email = self.reg_email.text().strip()
        pwd = self.reg_pwd.text()
        conf = self.reg_conf.text()

        if not username or not pwd:
            self.lbl_reg_error.setText("Заповніть обов'язкові поля (логін та пароль)")
            self.lbl_reg_error.setVisible(True)
            return

        if len(username) < 3:
            self.lbl_reg_error.setText("Логін має містити щонайменше 3 символи")
            self.lbl_reg_error.setVisible(True)
            return

        if len(pwd) < 4:
            self.lbl_reg_error.setText("Пароль має містити щонайменше 4 символи")
            self.lbl_reg_error.setVisible(True)
            return

        if pwd != conf:
            self.lbl_reg_error.setText("Паролі не співпадають!")
            self.lbl_reg_error.setVisible(True)
            return

        success, msg, new_id = self.db.register_user(username, pwd, email)
        if success and new_id:
            new_user = self.db.get_user_by_id(new_id)
            if new_user:
                self.current_user = new_user
                self.db.set_current_user(new_id, username)
                self.user_switched_signal.emit(new_user)
                CustomMessageBox.information(self, "Успіх", f"Користувача «{username}» успішно зареєстровано та обрано!")
                self.accept()
        else:
            self.lbl_reg_error.setText(msg)
            self.lbl_reg_error.setVisible(True)

    def on_logout_clicked(self):
        reply = CustomMessageBox.question(
            self,
            "Вихід з облікового запису",
            "Ви дійсно бажаєте вийти з поточного облікового запису?",
            yes_text="Вийти",
            no_text="Скасувати",
            is_danger=True
        )
        if reply == CustomMessageBox.Yes:
            self.user_logged_out_signal.emit()
            self.accept()

    # -----------------------------------------------------------------
    # THEME STYLING
    # -----------------------------------------------------------------
    def apply_theme(self):
        ff = FONT_FAMILY
        if self.is_dark:
            qss = """
                * {
                    font-family: "__FONT_FAMILY__";
                }
                QFrame#ModalCard {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 rgba(28, 43, 75, 248),
                        stop:0.5 rgba(20, 31, 56, 250),
                        stop:1 rgba(13, 22, 40, 252)
                    );
                    border: 1.8px solid #2B426B;
                    border-top: 2.2px solid #4895EF;
                    border-radius: 24px;
                }
                QLabel#Avatar {
                    background-color: #E86A33;
                    color: #FFFFFF;
                    font-size: 19px;
                    font-weight: 800;
                    border-radius: 22px;
                    border: 2px solid #D3541E;
                }
                QLabel#HeroTitle {
                    font-size: 17px;
                    font-weight: 800;
                    color: #FAF5EC;
                }
                QLabel#HeroSub {
                    font-size: 12px;
                    font-weight: 500;
                    color: #A6BFDC;
                }
                QPushButton#CloseXBtn {
                    background: transparent;
                    border: none;
                    border-radius: 15px;
                }
                QPushButton#CloseXBtn:hover {
                    background-color: rgba(232, 106, 51, 0.2);
                }
                QFrame#NavContainer {
                    background: #101B30;
                    border: 1.5px solid #2B426B;
                    border-radius: 20px;
                    padding: 3px;
                }
                QPushButton#NavActive {
                    background-color: #E86A33;
                    color: #FFFFFF;
                    font-size: 12px;
                    font-weight: 800;
                    padding: 0 18px;
                    border-radius: 17px;
                    border: 1.5px solid #D3541E;
                    border-bottom: 4px solid #9A3412;
                    min-height: 34px;
                    max-height: 34px;
                }
                QPushButton#NavInactive {
                    background: transparent;
                    color: #A6BFDC;
                    font-size: 12px;
                    font-weight: 600;
                    padding: 0 18px;
                    border-radius: 16px;
                    border: none;
                    min-height: 32px;
                    max-height: 32px;
                }
                QPushButton#NavInactive:hover {
                    color: #FAF5EC;
                    background-color: rgba(255, 255, 255, 0.08);
                }
                QFrame#FormCard {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 rgba(24, 38, 66, 240),
                        stop:0.6 rgba(18, 28, 50, 245),
                        stop:1 rgba(13, 22, 40, 250)
                    );
                    border: 1.5px solid #2B426B;
                    border-top: 1.8px solid #3D5B94;
                    border-radius: 18px;
                }
                QLabel#SectionHeader {
                    font-size: 11px;
                    font-weight: 800;
                    color: #F6AE2D;
                    letter-spacing: 0.6px;
                    text-transform: uppercase;
                }
                QLabel {
                    font-size: 12px;
                    font-weight: 600;
                    color: #FAF5EC;
                }
                QLineEdit {
                    background-color: rgba(14, 23, 41, 0.9);
                    color: #FAF5EC;
                    border: 1.5px solid #2B426B;
                    border-top: 1.8px solid #3D5B94;
                    border-radius: 12px;
                    padding: 7px 12px;
                    font-size: 12.5px;
                }
                QLineEdit:focus {
                    border: 2px solid #E86A33;
                    border-top: 2px solid #F6AE2D;
                    background-color: rgba(20, 32, 58, 0.95);
                }
                QPushButton#PrimaryBtn {
                    background-color: #2563EB;
                    color: #FFFFFF;
                    font-size: 13px;
                    font-weight: 800;
                    border-radius: 19px;
                    border: 2px solid #1D4ED8;
                    border-bottom: 5px solid #172554;
                    padding: 0 22px;
                    min-height: 38px;
                    max-height: 38px;
                }
                QPushButton#PrimaryBtn:hover {
                    background-color: #3B82F6;
                    border-color: #2563EB;
                    border-bottom-color: #172554;
                }
                QPushButton#PrimaryBtn:pressed {
                    border-bottom: 2px solid #172554;
                    padding-top: 3px;
                }
                QPushButton#DangerBtn {
                    background-color: #E64980;
                    color: #FFFFFF;
                    font-size: 12px;
                    font-weight: 800;
                    padding: 0 18px;
                    border-radius: 19px;
                    border: 1.5px solid #C2255C;
                    border-bottom: 5px solid #881337;
                    min-height: 38px;
                    max-height: 38px;
                }
                QPushButton#DangerBtn:hover {
                    background-color: #F06595;
                    border-color: #E64980;
                    border-bottom-color: #881337;
                }
                QPushButton#DangerBtn:pressed {
                    border-bottom: 1.5px solid #881337;
                    padding-top: 3px;
                }
                QPushButton#CloseBtn {
                    background-color: #FFF8DE;
                    color: #1E3A8A;
                    font-size: 12px;
                    font-weight: 800;
                    padding: 0 20px;
                    border-radius: 19px;
                    border: 2px solid #F59E0B;
                    border-bottom: 5px solid #D97706;
                    min-height: 38px;
                    max-height: 38px;
                }
                QPushButton#CloseBtn:hover {
                    background-color: #FFF3C4;
                    border-color: #F59E0B;
                    border-bottom-color: #D97706;
                }
                QPushButton#CloseBtn:pressed {
                    border-bottom: 2px solid #D97706;
                    padding-top: 3px;
                }
            """
            self.setStyleSheet(qss.replace("__FONT_FAMILY__", ff))
        else:
            qss = """
                * {
                    font-family: "__FONT_FAMILY__";
                }
                QFrame#ModalCard {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 rgba(255, 255, 255, 252),
                        stop:0.6 rgba(250, 252, 255, 248),
                        stop:1 rgba(243, 247, 254, 252)
                    );
                    border: 1.8px solid #D2DCED;
                    border-top: 2.2px solid #F6AE2D;
                    border-radius: 24px;
                }
                QLabel#Avatar {
                    background-color: #E86A33;
                    color: #FFFFFF;
                    font-size: 19px;
                    font-weight: 800;
                    border-radius: 22px;
                    border: 2px solid #D3541E;
                }
                QLabel#HeroTitle {
                    font-size: 17px;
                    font-weight: 800;
                    color: #1A283E;
                }
                QLabel#HeroSub {
                    font-size: 12px;
                    font-weight: 500;
                    color: #5A749A;
                }
                QPushButton#CloseXBtn {
                    background: transparent;
                    border: none;
                    border-radius: 15px;
                }
                QPushButton#CloseXBtn:hover {
                    background-color: #DEE7F6;
                }
                QFrame#NavContainer {
                    background-color: #EAF0FA;
                    border: 1.5px solid #D2DCED;
                    border-radius: 20px;
                    padding: 3px;
                }
                QPushButton#NavActive {
                    background-color: #E86A33;
                    color: #FFFFFF;
                    font-size: 12px;
                    font-weight: 800;
                    padding: 0 18px;
                    border-radius: 17px;
                    border: 1.5px solid #D3541E;
                    border-bottom: 4px solid #9A3412;
                    min-height: 34px;
                    max-height: 34px;
                }
                QPushButton#NavInactive {
                    background: transparent;
                    color: #4B638A;
                    font-size: 12px;
                    font-weight: 600;
                    padding: 0 18px;
                    border-radius: 16px;
                    border: none;
                    min-height: 32px;
                    max-height: 32px;
                }
                QPushButton#NavInactive:hover {
                    color: #1A283E;
                    background-color: #DEE7F6;
                }
                QFrame#FormCard {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 rgba(255, 255, 255, 248),
                        stop:0.6 rgba(250, 252, 255, 245),
                        stop:1 rgba(243, 247, 254, 250)
                    );
                    border: 1.8px solid #D2DCED;
                    border-top: 2.2px solid #F6AE2D;
                    border-radius: 18px;
                }
                QLabel#SectionHeader {
                    font-size: 11px;
                    font-weight: 800;
                    color: #E86A33;
                    letter-spacing: 0.6px;
                    text-transform: uppercase;
                }
                QLabel {
                    font-size: 12px;
                    font-weight: 600;
                    color: #1A283E;
                }
                QLineEdit {
                    background-color: #FFFFFF;
                    color: #1A283E;
                    border: 1.8px solid #D2DCED;
                    border-top: 2px solid #F6AE2D;
                    border-radius: 12px;
                    padding: 7px 12px;
                    font-size: 12.5px;
                }
                QLineEdit:focus {
                    border: 2px solid #E86A33;
                    border-top: 2px solid #F6AE2D;
                    background-color: #FFFEFA;
                }
                QPushButton#PrimaryBtn {
                    background-color: #2563EB;
                    color: #FFFFFF;
                    font-size: 13px;
                    font-weight: 800;
                    border-radius: 19px;
                    border: 2px solid #1D4ED8;
                    border-bottom: 5px solid #172554;
                    padding: 0 22px;
                    min-height: 38px;
                    max-height: 38px;
                }
                QPushButton#PrimaryBtn:hover {
                    background-color: #3B82F6;
                    border-color: #2563EB;
                    border-bottom-color: #172554;
                }
                QPushButton#PrimaryBtn:pressed {
                    border-bottom: 2px solid #172554;
                    padding-top: 3px;
                }
                QPushButton#DangerBtn {
                    background-color: #E64980;
                    color: #FFFFFF;
                    font-size: 12px;
                    font-weight: 800;
                    padding: 0 18px;
                    border-radius: 19px;
                    border: 1.5px solid #C2255C;
                    border-bottom: 5px solid #881337;
                    min-height: 38px;
                    max-height: 38px;
                }
                QPushButton#DangerBtn:hover {
                    background-color: #F06595;
                    border-color: #E64980;
                    border-bottom-color: #881337;
                }
                QPushButton#DangerBtn:pressed {
                    border-bottom: 1.5px solid #881337;
                    padding-top: 3px;
                }
                QPushButton#CloseBtn {
                    background-color: #FFF8DE;
                    color: #1E3A8A;
                    font-size: 12px;
                    font-weight: 800;
                    padding: 0 20px;
                    border-radius: 19px;
                    border: 2px solid #F59E0B;
                    border-bottom: 5px solid #D97706;
                    min-height: 38px;
                    max-height: 38px;
                }
                QPushButton#CloseBtn:hover {
                    background-color: #FFF3C4;
                    border-color: #F59E0B;
                    border-bottom-color: #D97706;
                }
                QPushButton#CloseBtn:pressed {
                    border-bottom: 2px solid #D97706;
                    padding-top: 3px;
                }
            """
            self.setStyleSheet(qss.replace("__FONT_FAMILY__", ff))
