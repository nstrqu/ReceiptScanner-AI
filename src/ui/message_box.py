# -*- coding: utf-8 -*-
"""
Modern Frameless Message Box & Modal Alerts for ReceiptScanner AI.
Replaces generic OS QMessageBox with high-contrast, theme-aware, 
accessible emerald modal dialogs.
"""
from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QGraphicsDropShadowEffect, QMessageBox
)

from src.ui.icons import get_icon, get_pixmap
from src.ui.theme import FONT_FAMILY


class CustomMessageBoxResult(int):
    """
    Subclass of int for compatibility with both:
      - `if reply == QMessageBox.Yes`
      - `if reply == CustomMessageBox.Yes`
      - `if reply:` (evaluates True only for Yes/Ok, False for No/Cancel)
    """
    def __bool__(self):
        return self == QMessageBox.Yes or self == QMessageBox.Ok


class CustomMessageBox(QDialog):
    # Compatibility constants with QMessageBox
    Yes = CustomMessageBoxResult(QMessageBox.Yes)
    No = CustomMessageBoxResult(QMessageBox.No)
    Ok = CustomMessageBoxResult(QMessageBox.Ok)
    Cancel = CustomMessageBoxResult(QMessageBox.Cancel)

    def __init__(
        self,
        parent=None,
        title: str = "",
        text: str = "",
        box_type: str = "information",  # "information", "warning", "critical", "question"
        yes_text: str = "Так",
        no_text: str = "Скасувати",
        ok_text: str = "Зрозуміло",
        is_danger: bool = False,
        is_dark: bool = True
    ):
        super().__init__(parent)
        self.box_type = box_type
        self.is_dark = is_dark
        self.is_danger = is_danger
        self._drag_pos = QPoint()
        self.result_code = self.No if box_type == "question" else self.Ok

        # Frameless and translucent setup
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(True)
        self.setMinimumWidth(430)
        self.setMaximumWidth(520)

        self._init_ui(title, text, yes_text, no_text, ok_text)
        self._apply_styling()

    def _init_ui(self, title: str, text: str, yes_text: str, no_text: str, ok_text: str):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(12, 12, 12, 12)

        # Card container
        self.card = QFrame()
        self.card.setObjectName("ModalCard")

        # Soft drop shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(0, 0, 0, 160 if self.is_dark else 40))
        shadow.setOffset(0, 6)
        self.card.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(0, 0, 0, 0)
        card_layout.setSpacing(0)

        # -------------------------------------------------------------
        # 1. Custom Draggable Header Bar
        # -------------------------------------------------------------
        self.header_bar = QFrame()
        self.header_bar.setObjectName("ModalHeader")
        h_layout = QHBoxLayout(self.header_bar)
        h_layout.setContentsMargins(16, 12, 12, 12)
        h_layout.setSpacing(10)

        # Determine header icon and accent color
        icon_name, accent_color = self._get_type_meta()
        lbl_h_icon = QLabel()
        lbl_h_icon.setPixmap(get_pixmap(icon_name, accent_color, 18))
        h_layout.addWidget(lbl_h_icon)

        self.lbl_title = QLabel(title or "Повідомлення")
        self.lbl_title.setObjectName("ModalTitle")
        self.lbl_title.setStyleSheet("font-weight: 700; font-size: 14px;")
        h_layout.addWidget(self.lbl_title)
        h_layout.addStretch()

        btn_close = QPushButton()
        btn_close.setObjectName("ModalCloseBtn")
        btn_close.setIcon(get_icon("close", "#94A3B8" if self.is_dark else "#64748B", 14))
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.setFixedSize(28, 28)
        btn_close.clicked.connect(self._on_close_clicked)
        h_layout.addWidget(btn_close)

        card_layout.addWidget(self.header_bar)

        # -------------------------------------------------------------
        # 2. Body Area (Icon Badge + Message Text)
        # -------------------------------------------------------------
        body_widget = QWidget()
        body_layout = QHBoxLayout(body_widget)
        body_layout.setContentsMargins(20, 18, 20, 18)
        body_layout.setSpacing(16)

        # Icon badge
        self.badge_frame = QFrame()
        self.badge_frame.setFixedSize(46, 46)
        self.badge_frame.setObjectName("IconBadge")
        badge_layout = QVBoxLayout(self.badge_frame)
        badge_layout.setContentsMargins(0, 0, 0, 0)
        badge_layout.setAlignment(Qt.AlignCenter)

        badge_icon_lbl = QLabel()
        badge_icon_lbl.setPixmap(get_pixmap(icon_name, accent_color, 26))
        badge_icon_lbl.setAlignment(Qt.AlignCenter)
        badge_layout.addWidget(badge_icon_lbl)
        body_layout.addWidget(self.badge_frame, 0, Qt.AlignTop)

        # Text label
        self.lbl_msg = QLabel(text)
        self.lbl_msg.setObjectName("ModalText")
        self.lbl_msg.setWordWrap(True)
        self.lbl_msg.setTextFormat(Qt.PlainText)
        self.lbl_msg.setStyleSheet("font-size: 13px; line-height: 1.45;")
        body_layout.addWidget(self.lbl_msg, 1)

        card_layout.addWidget(body_widget)

        # -------------------------------------------------------------
        # 3. Action Buttons Row
        # -------------------------------------------------------------
        btn_bar = QFrame()
        btn_bar.setObjectName("ModalFooter")
        bb_layout = QHBoxLayout(btn_bar)
        bb_layout.setContentsMargins(20, 10, 20, 16)
        bb_layout.setSpacing(10)
        bb_layout.addStretch()

        if self.box_type == "question":
            # Cancel / No button
            self.btn_no = QPushButton(no_text)
            self.btn_no.setObjectName("SecondaryBtn")
            self.btn_no.setCursor(Qt.PointingHandCursor)
            self.btn_no.setMinimumHeight(36)
            self.btn_no.setMinimumWidth(100)
            self.btn_no.clicked.connect(self._on_no_clicked)
            bb_layout.addWidget(self.btn_no)

            # Confirm / Yes button
            self.btn_yes = QPushButton(yes_text)
            if self.is_danger:
                self.btn_yes.setObjectName("DangerBtn")
            else:
                self.btn_yes.setObjectName("PrimaryBtn")
            self.btn_yes.setCursor(Qt.PointingHandCursor)
            self.btn_yes.setMinimumHeight(36)
            self.btn_yes.setMinimumWidth(100)
            self.btn_yes.clicked.connect(self._on_yes_clicked)
            bb_layout.addWidget(self.btn_yes)
            self.btn_yes.setDefault(True)
        else:
            # Single OK / Got it button
            self.btn_ok = QPushButton(ok_text)
            self.btn_ok.setObjectName("PrimaryBtn")
            self.btn_ok.setCursor(Qt.PointingHandCursor)
            self.btn_ok.setMinimumHeight(36)
            self.btn_ok.setMinimumWidth(110)
            self.btn_ok.clicked.connect(self._on_ok_clicked)
            bb_layout.addWidget(self.btn_ok)
            self.btn_ok.setDefault(True)

        card_layout.addWidget(btn_bar)
        outer_layout.addWidget(self.card)

    def _get_type_meta(self):
        """Returns (icon_name, accent_color) based on box_type."""
        if self.box_type == "question":
            return ("help-circle", "#38BDF8" if self.is_dark else "#0284C7")
        elif self.box_type == "warning":
            return ("warning", "#F59E0B")
        elif self.box_type == "critical":
            return ("alert-circle", "#EF4444")
        else:  # information / success
            return ("check-circle", "#FF2A85" if self.is_dark else "#FF4D8D")

    def _on_yes_clicked(self):
        self.result_code = self.Yes
        self.accept()

    def _on_no_clicked(self):
        self.result_code = self.No
        self.reject()

    def _on_ok_clicked(self):
        self.result_code = self.Ok
        self.accept()

    def _on_close_clicked(self):
        self.result_code = self.No if self.box_type == "question" else self.Ok
        self.reject()

    # -------------------------------------------------------------
    # Mouse Dragging Support for Frameless Window
    # -------------------------------------------------------------
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton and not self._drag_pos.isNull():
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_pos = QPoint()
        event.accept()

    # -------------------------------------------------------------
    # Styling (Dark & Light)
    # -------------------------------------------------------------
    def _apply_styling(self):
        ff = FONT_FAMILY
        icon_name, accent = self._get_type_meta()

        if self.is_dark:
            qss = f"""
                * {{
                    font-family: "{ff}";
                }}
                QFrame#ModalCard {{
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 rgba(28, 43, 75, 248),
                        stop:0.5 rgba(20, 31, 56, 250),
                        stop:1 rgba(13, 22, 40, 252)
                    );
                    border: 1.8px solid #2B426B;
                    border-top: 2.2px solid #4895EF;
                    border-radius: 24px;
                }}
                QFrame#ModalHeader {{
                    background: rgba(20, 31, 56, 0.88);
                    border-top-left-radius: 22px;
                    border-top-right-radius: 22px;
                    border-bottom: 1.5px solid #2B426B;
                }}
                QLabel#ModalTitle {{
                    color: #FAF5EC;
                    font-weight: 800;
                }}
                QPushButton#ModalCloseBtn {{
                    background: transparent;
                    border: none;
                    border-radius: 12px;
                }}
                QPushButton#ModalCloseBtn:hover {{
                    background-color: rgba(232, 106, 51, 0.2);
                }}
                QFrame#IconBadge {{
                    background-color: rgba(246, 174, 45, 0.22);
                    border: 1.5px solid rgba(246, 174, 45, 0.55);
                    border-top: 2px solid rgba(255, 226, 156, 0.85);
                    border-radius: 23px;
                }}
                QLabel#ModalText {{
                    color: #FAF5EC;
                    font-size: 13.5px;
                }}
                QPushButton#PrimaryBtn {{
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
                }}
                QPushButton#PrimaryBtn:hover {{
                    background-color: #3B82F6;
                    border-color: #2563EB;
                    border-bottom-color: #172554;
                }}
                QPushButton#PrimaryBtn:pressed {{
                    border-bottom: 2px solid #172554;
                    padding-top: 3px;
                }}
                QPushButton#DangerBtn {{
                    background-color: #E64980;
                    color: #FFFFFF;
                    border: 1.5px solid #C2255C;
                    border-bottom: 5px solid #881337;
                    border-radius: 20px;
                    font-weight: 800;
                    font-size: 13.5px;
                    padding: 0 24px;
                    min-height: 40px;
                    max-height: 40px;
                }}
                QPushButton#DangerBtn:hover {{
                    background-color: #F06595;
                    border-color: #E64980;
                    border-bottom-color: #881337;
                }}
                QPushButton#DangerBtn:pressed {{
                    border-bottom: 1.5px solid #881337;
                    padding-top: 3px;
                }}
                QPushButton#SecondaryBtn {{
                    background-color: #FFF8DE;
                    color: #1E3A8A;
                    font-weight: 800;
                    font-size: 13px;
                    border: 2px solid #F59E0B;
                    border-bottom: 5px solid #D97706;
                    border-radius: 20px;
                    padding: 0 22px;
                    min-height: 40px;
                    max-height: 40px;
                }}
                QPushButton#SecondaryBtn:hover {{
                    background-color: #FFF3C4;
                    border-color: #F59E0B;
                    border-bottom-color: #D97706;
                }}
                QPushButton#SecondaryBtn:pressed {{
                    border-bottom: 2px solid #D97706;
                    padding-top: 3px;
                }}
            """
        else:
            qss = f"""
                * {{
                    font-family: "{ff}";
                }}
                QFrame#ModalCard {{
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 rgba(255, 255, 255, 252),
                        stop:0.6 rgba(250, 252, 255, 248),
                        stop:1 rgba(243, 247, 254, 252)
                    );
                    border: 1.8px solid #D2DCED;
                    border-top: 2.2px solid #F6AE2D;
                    border-radius: 24px;
                }}
                QFrame#ModalHeader {{
                    background: rgba(243, 247, 254, 0.95);
                    border-top-left-radius: 22px;
                    border-top-right-radius: 22px;
                    border-bottom: 1.8px solid #D2DCED;
                }}
                QLabel#ModalTitle {{
                    color: #1A283E;
                    font-weight: 800;
                }}
                QPushButton#ModalCloseBtn {{
                    background: transparent;
                    border: none;
                    border-radius: 12px;
                }}
                QPushButton#ModalCloseBtn:hover {{
                    background-color: rgba(239, 68, 68, 0.12);
                }}
                QFrame#IconBadge {{
                    background-color: rgba(246, 174, 45, 0.22);
                    border: 1.5px solid rgba(246, 174, 45, 0.55);
                    border-top: 2px solid #FFFFFF;
                    border-radius: 23px;
                }}
                QLabel#ModalText {{
                    color: #1A283E;
                    font-size: 13.5px;
                }}
                QPushButton#PrimaryBtn {{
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
                }}
                QPushButton#PrimaryBtn:hover {{
                    background-color: #3B82F6;
                    border-color: #2563EB;
                    border-bottom-color: #172554;
                }}
                QPushButton#PrimaryBtn:pressed {{
                    border-bottom: 2px solid #172554;
                    padding-top: 3px;
                }}
                QPushButton#DangerBtn {{
                    background-color: #E64980;
                    color: #FFFFFF;
                    border: 1.5px solid #C2255C;
                    border-bottom: 5px solid #881337;
                    border-radius: 20px;
                    font-weight: 800;
                    font-size: 13.5px;
                    padding: 0 24px;
                    min-height: 40px;
                    max-height: 40px;
                }}
                QPushButton#DangerBtn:hover {{
                    background-color: #F06595;
                    border-color: #E64980;
                    border-bottom-color: #881337;
                }}
                QPushButton#DangerBtn:pressed {{
                    border-bottom: 1.5px solid #881337;
                    padding-top: 3px;
                }}
                QPushButton#SecondaryBtn {{
                    background-color: #FFF8DE;
                    color: #1E3A8A;
                    font-weight: 800;
                    font-size: 13px;
                    border: 2px solid #F59E0B;
                    border-bottom: 5px solid #D97706;
                    border-radius: 20px;
                    padding: 0 22px;
                    min-height: 40px;
                    max-height: 40px;
                }}
                QPushButton#SecondaryBtn:hover {{
                    background-color: #FFF3C4;
                    border-color: #F59E0B;
                    border-bottom-color: #D97706;
                }}
                QPushButton#SecondaryBtn:pressed {{
                    border-bottom: 2px solid #D97706;
                    padding-top: 3px;
                }}
            """
        self.setStyleSheet(qss)

    # -------------------------------------------------------------
    # Static Drop-in Helpers for Easy Replacement of QMessageBox
    # -------------------------------------------------------------
    @staticmethod
    def _detect_is_dark(parent) -> bool:
        """Heuristic to detect active dark theme from parent hierarchy."""
        if parent is not None:
            if hasattr(parent, "is_dark"):
                return bool(parent.is_dark)
            if hasattr(parent, "is_dark_theme"):
                return bool(parent.is_dark_theme)
            top = parent.window()
            if hasattr(top, "is_dark_theme"):
                return bool(top.is_dark_theme)
            if hasattr(top, "is_dark"):
                return bool(top.is_dark)
        return True

    @classmethod
    def information(cls, parent, title: str, text: str, ok_text: str = "Зрозуміло") -> CustomMessageBoxResult:
        is_dark = cls._detect_is_dark(parent)
        dlg = cls(parent, title=title, text=text, box_type="information", ok_text=ok_text, is_dark=is_dark)
        dlg.exec()
        return dlg.result_code

    @classmethod
    def warning(cls, parent, title: str, text: str, ok_text: str = "Зрозуміло") -> CustomMessageBoxResult:
        is_dark = cls._detect_is_dark(parent)
        dlg = cls(parent, title=title, text=text, box_type="warning", ok_text=ok_text, is_dark=is_dark)
        dlg.exec()
        return dlg.result_code

    @classmethod
    def critical(cls, parent, title: str, text: str, ok_text: str = "Зрозуміло") -> CustomMessageBoxResult:
        is_dark = cls._detect_is_dark(parent)
        dlg = cls(parent, title=title, text=text, box_type="critical", ok_text=ok_text, is_dark=is_dark)
        dlg.exec()
        return dlg.result_code

    @classmethod
    def question(
        cls,
        parent,
        title: str,
        text: str,
        buttons=None,  # accepted for QMessageBox.Yes | QMessageBox.No signature compatibility
        default_button=None,
        yes_text: str = "Так",
        no_text: str = "Скасувати",
        is_danger: bool = False
    ) -> CustomMessageBoxResult:
        is_dark = cls._detect_is_dark(parent)
        dlg = cls(
            parent,
            title=title,
            text=text,
            box_type="question",
            yes_text=yes_text,
            no_text=no_text,
            is_danger=is_danger,
            is_dark=is_dark
        )
        dlg.exec()
        return dlg.result_code

