# -*- coding: utf-8 -*-
"""
Aesthetic Design System for Cross-Platform Receipt Scanner:
  70s Retro Pop Groovy Waves: Blue, Yellow, Orange & Coral Pink accents.
  1. Dark Theme: Deep Retro Indigo Navy Base (#0D1627 -> #1E2D4A),
     Vibrant Tangerine Orange Pill Buttons (#E86A33),
     Sunflower Yellow & Electric Denim Blue accents (#F6AE2D, #3A86FF),
     Retro Coral Pink highlights (#E64980).
  2. Light Theme: Warm Clean Ivory Base (#FFFFFF -> #F1F4FA),
     Tangerine Orange & Golden Mustard Buttons (#E86A33, #F6AE2D),
     Retro Blue & Coral Slate Cards (#3A86FF, #E64980).
"""

def get_system_font_family() -> str:
    try:
        from PySide6.QtGui import QFontDatabase, QGuiApplication
        if QGuiApplication.instance():
            families = QFontDatabase.families()
            for fam in ["Segoe UI Variable Text", "Segoe UI", "Roboto", "Arial"]:
                if fam in families:
                    return fam
    except Exception:
        pass
    return "Segoe UI Variable Text"

FONT_FAMILY = get_system_font_family()

_RAW_DARK_STYLESHEET = """
* {
    font-family: "__SYSTEM_FONT__";
}

QMainWindow, QDialog, QWidget#CentralWidget {
    background: qradialgradient(cx:0.5, cy:0.2, radius:0.85, fx:0.5, fy:0.18,
        stop:0 #1E2D4A,
        stop:0.35 #131E35,
        stop:0.7 #0D1627,
        stop:1 #080E1A
    );
    color: #FAF5EC;
    font-size: 13px;
}

QWidget {
    color: #FAF5EC;
    background-color: transparent;
}

/* Tooltips */
QToolTip {
    background-color: #131E35;
    color: #FAF5EC;
    border: 1.5px solid #3A86FF;
    border-radius: 10px;
    padding: 7px 12px;
    font-size: 12px;
}

/* Tab Bar */
QTabWidget {
    background: transparent;
}

QTabWidget::pane {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(28, 43, 75, 238),
        stop:0.55 rgba(20, 31, 56, 242),
        stop:1 rgba(13, 22, 40, 252)
    );
    border: 1.8px solid #2B426B;
    border-top: 2.2px solid #4895EF;
    border-radius: 22px;
    padding: 10px;
}

QTabBar {
    background: transparent;
    qproperty-drawBase: 0;
}

QTabBar::tab {
    background-color: #182642;
    color: #D6E3F8;
    padding: 10px 24px;
    margin-right: 8px;
    margin-bottom: 6px;
    border-radius: 20px;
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

QTabBar::tab:hover:!selected {
    background-color: #283C64;
    color: #FFFFFF;
    border-color: #3A86FF;
}

/* Corner Controls (Theme & Account) */
QPushButton#ThemeToggleBtn {
    background-color: #1E2D4A;
    border: 1.5px solid #2B426B;
    border-bottom: 3px solid #0D1627;
    border-radius: 19px;
    padding: 5px;
    min-width: 38px;
    min-height: 38px;
    max-width: 38px;
    max-height: 38px;
}
QPushButton#ThemeToggleBtn:hover {
    background-color: #283C64;
    border-color: #F6AE2D;
    border-bottom-color: #0D1627;
}
QPushButton#ThemeToggleBtn:pressed {
    border-bottom: 1.5px solid #0D1627;
    padding-top: 7px;
}

QPushButton#AccountBtn {
    background-color: #1E2D4A;
    border: 1.5px solid #2B426B;
    border-bottom: 3px solid #0D1627;
    border-radius: 19px;
    color: #FAF5EC;
    font-weight: 700;
    font-size: 12.5px;
    padding: 0 20px 2px 20px;
    min-height: 38px;
    max-height: 38px;
}
QPushButton#AccountBtn:hover {
    background-color: #283C64;
    border-color: #E86A33;
    border-bottom-color: #0D1627;
    color: #FFFFFF;
}
QPushButton#AccountBtn:pressed {
    border-bottom: 1.5px solid #0D1627;
    padding-top: 4px;
}

/* Headings & Labels */
QLabel {
    color: #FAF5EC;
    background-color: transparent;
}

QLabel#PageTitle {
    font-size: 22px;
    font-weight: 800;
    color: #F6AE2D;
    letter-spacing: -0.3px;
}

QLabel#SectionHeader {
    font-size: 14.5px;
    font-weight: 800;
    color: #FF773D;
    letter-spacing: -0.2px;
}

QLabel#SubText {
    color: #A6BFDC;
    font-size: 12px;
}

/* Cards & Containers */
QFrame#Card, QFrame#StatsCard, QFrame#PreviewCard {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(28, 43, 75, 235),
        stop:0.55 rgba(20, 31, 56, 240),
        stop:1 rgba(13, 22, 40, 248)
    );
    border: 1.8px solid #2B426B;
    border-top: 2.2px solid #4895EF;
    border-radius: 20px;
}

/* Buttons (Tactile 3D Retro Pill — border-bottom ledge) */
QPushButton {
    font-weight: 700;
    font-size: 13px;
    border-radius: 20px;
    padding: 0 22px;
    min-height: 40px;
    max-height: 40px;
    border: 1.5px solid #2B426B;
    border-bottom: 4px solid #0D1627;
    background-color: #1E2D4A;
    color: #FAF5EC;
}

QPushButton:hover {
    background-color: #283C64;
    border-color: #3A86FF;
    border-bottom-color: #0D1627;
    color: #FFFFFF;
}

QPushButton:pressed {
    border-bottom: 1.5px solid #0D1627;
    padding-top: 3px;
}

QPushButton:disabled {
    background: rgba(19, 30, 53, 0.4);
    color: #4B638A;
    border-color: #1E2D4A;
    border-bottom-color: #1E2D4A;
}

/* Primary Action Button (Cobalt Blue 3D Pill — like "Розминка") */
QPushButton#PrimaryButton, QPushButton#RecognizeBtn {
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

QPushButton#PrimaryButton:hover, QPushButton#RecognizeBtn:hover {
    background-color: #3B82F6;
    border-color: #2563EB;
    border-bottom-color: #172554;
}

QPushButton#PrimaryButton:pressed, QPushButton#RecognizeBtn:pressed {
    border-bottom: 2px solid #172554;
    padding-top: 3px;
}

/* Secondary Action Button (Warm Cream / Amber 3D Pill — like "Скинути таймер") */
QPushButton#SecondaryButton, QPushButton#SuccessButton {
    background-color: #FFF8DE;
    color: #1E3A8A;
    border: 2px solid #F59E0B;
    border-bottom: 5px solid #D97706;
    border-radius: 20px;
    font-weight: 800;
    font-size: 13px;
    padding: 0 22px;
    min-height: 40px;
    max-height: 40px;
}
QPushButton#SecondaryButton:hover, QPushButton#SuccessButton:hover {
    background-color: #FFF3C4;
    border-color: #F59E0B;
    border-bottom-color: #D97706;
}
QPushButton#SecondaryButton:pressed, QPushButton#SuccessButton:pressed {
    border-bottom: 2px solid #D97706;
    padding-top: 3px;
}

/* Danger / Delete Button (Retro Coral Pink 3D Pill) */
QPushButton#DangerButton, QPushButton#DeleteBtn {
    background-color: #E64980;
    color: #FFFFFF;
    border: 1.5px solid #C2255C;
    border-bottom: 5px solid #881337;
    border-radius: 20px;
    font-weight: 800;
    font-size: 13px;
    padding: 0 22px;
    min-height: 40px;
    max-height: 40px;
}
QPushButton#DangerButton:hover, QPushButton#DeleteBtn:hover {
    background-color: #F06595;
    border-color: #E64980;
    border-bottom-color: #881337;
}
QPushButton#DangerButton:pressed, QPushButton#DeleteBtn:pressed {
    border-bottom: 1.5px solid #881337;
    padding-top: 3px;
}

/* Mode Switcher Pills */
QFrame#ModeSwitcher {
    background: rgba(14, 23, 41, 0.88);
    border: 1.5px solid #2B426B;
    border-top: 1.8px solid #3D5B94;
    border-radius: 20px;
    padding: 3px;
}

QPushButton#ModeActive {
    background-color: #E86A33;
    color: #FFFFFF;
    border: 1.5px solid #D3541E;
    border-bottom: 4px solid #9A3412;
    border-radius: 18px;
    font-weight: 800;
    font-size: 12.5px;
    padding: 0 20px;
    min-height: 34px;
    max-height: 34px;
}

QPushButton#ModeInactive {
    background: transparent;
    color: #A6BFDC;
    border: none;
    font-weight: 700;
    font-size: 12.5px;
    padding: 7px 20px;
    border-radius: 18px;
}

QPushButton#ModeInactive:hover {
    color: #FFFFFF;
    background-color: rgba(255, 255, 255, 0.08);
}

/* Form Inputs */
QLineEdit, QDateEdit, QSpinBox, QDoubleSpinBox {
    background-color: rgba(14, 23, 41, 0.9);
    color: #FAF5EC;
    border: 1.5px solid #2B426B;
    border-top: 1.8px solid #3D5B94;
    border-radius: 14px;
    padding: 8px 14px;
    font-size: 13px;
    selection-background-color: #3A86FF;
    selection-color: #FFFFFF;
}

QLineEdit:focus, QDateEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 2px solid #E86A33;
    border-top: 2px solid #F6AE2D;
    background-color: rgba(20, 32, 58, 0.95);
}

/* ComboBox */
QComboBox {
    background-color: #182642;
    color: #FAF5EC;
    border: 1.5px solid #2B426B;
    border-radius: 18px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 600;
}

QComboBox:focus, QComboBox:on {
    border: 2px solid #E86A33;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 28px;
    border-left: 1px solid #2B426B;
}

QComboBox QAbstractItemView {
    background-color: #131E35;
    color: #FAF5EC;
    border: 1.5px solid #2B426B;
    border-top: 1.8px solid #F6AE2D;
    border-radius: 14px;
    selection-background-color: #E86A33;
    selection-color: #FFFFFF;
    padding: 6px;
    outline: none;
}

/* Tables */
QTableWidget, QTableView {
    background-color: rgba(14, 23, 41, 0.7);
    alternate-background-color: rgba(20, 31, 56, 0.5);
    color: #FAF5EC;
    gridline-color: #1E2D4A;
    border: 1.5px solid #2B426B;
    border-radius: 16px;
    selection-background-color: rgba(58, 134, 255, 0.35);
    selection-color: #FFFFFF;
    font-size: 12.5px;
}

QHeaderView::section {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #1E2D4A,
        stop:1 #131E35
    );
    color: #F6AE2D;
    font-weight: 800;
    font-size: 11.5px;
    border: none;
    border-right: 1px solid #2B426B;
    border-bottom: 2px solid #2B426B;
    padding: 8px 10px;
    letter-spacing: 0.5px;
}

/* ScrollBars */
QScrollBar:vertical {
    background: #0D1627;
    width: 10px;
    border-radius: 5px;
    margin: 2px;
}

QScrollBar::handle:vertical {
    background: #2B426B;
    min-height: 24px;
    border-radius: 5px;
}

QScrollBar::handle:vertical:hover {
    background: #E86A33;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
"""

_RAW_LIGHT_STYLESHEET = """
* {
    font-family: "__SYSTEM_FONT__";
}

QMainWindow, QDialog, QWidget#CentralWidget {
    background: qradialgradient(cx:0.5, cy:0.2, radius:0.85, fx:0.5, fy:0.18,
        stop:0 #FFFFFF,
        stop:0.45 #F8FAFD,
        stop:0.8 #F1F4FA,
        stop:1 #E7EDF7
    );
    color: #1A283E;
    font-size: 13px;
}

QWidget {
    color: #1A283E;
    background-color: transparent;
}

/* Tooltips */
QToolTip {
    background-color: #FFFFFF;
    color: #1A283E;
    border: 1.5px solid #3A86FF;
    border-radius: 10px;
    padding: 7px 12px;
    font-size: 12px;
}

/* Tab Bar */
QTabWidget {
    background: transparent;
}

QTabWidget::pane {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(255, 255, 255, 252),
        stop:0.6 rgba(250, 252, 255, 248),
        stop:1 rgba(243, 247, 254, 252)
    );
    border: 1.8px solid #D2DCED;
    border-top: 2.2px solid #F6AE2D;
    border-radius: 22px;
    padding: 10px;
}

QTabBar {
    background: transparent;
    qproperty-drawBase: 0;
}

QTabBar::tab {
    background-color: #F1F4FA;
    color: #4B638A;
    padding: 10px 24px;
    margin-right: 8px;
    margin-bottom: 6px;
    border-radius: 20px;
    font-weight: 700;
    font-size: 13px;
    border: 1.5px solid #CAD7EC;
}

QTabBar::tab:selected {
    background-color: #E86A33;
    color: #FFFFFF;
    border: 1.5px solid #D3541E;
    border-bottom: 4px solid #9A3412;
    font-weight: 800;
}

QTabBar::tab:hover:!selected {
    background-color: #E4ECF7;
    color: #1A283E;
    border-color: #3A86FF;
}

/* Corner Controls */
QPushButton#ThemeToggleBtn {
    background-color: #FFFFFF;
    border: 1.5px solid #CAD7EC;
    border-bottom: 3px solid #B0C4DE;
    border-radius: 19px;
    padding: 5px;
    min-width: 38px;
    min-height: 38px;
    max-width: 38px;
    max-height: 38px;
}
QPushButton#ThemeToggleBtn:hover {
    background-color: #FFF9EE;
    border-color: #F6AE2D;
    border-bottom-color: #B0C4DE;
}
QPushButton#ThemeToggleBtn:pressed {
    border-bottom: 1.5px solid #B0C4DE;
    padding-top: 7px;
}

QPushButton#AccountBtn {
    background-color: #FFFFFF;
    border: 1.5px solid #CAD7EC;
    border-bottom: 3px solid #B0C4DE;
    border-radius: 19px;
    color: #1A283E;
    font-weight: 700;
    font-size: 12.5px;
    padding: 0 20px 2px 20px;
    min-height: 38px;
    max-height: 38px;
}
QPushButton#AccountBtn:hover {
    background-color: #FFF5EE;
    border-color: #E86A33;
    border-bottom-color: #B0C4DE;
    color: #E86A33;
}
QPushButton#AccountBtn:pressed {
    border-bottom: 1.5px solid #B0C4DE;
    padding-top: 4px;
}

/* Headings & Labels */
QLabel {
    color: #1A283E;
    background-color: transparent;
}

QLabel#PageTitle {
    font-size: 22px;
    font-weight: 800;
    color: #E86A33;
    letter-spacing: -0.3px;
}

QLabel#SectionHeader {
    font-size: 14.5px;
    font-weight: 800;
    color: #E86A33;
    letter-spacing: -0.2px;
}

QLabel#SubText {
    color: #5A749A;
    font-size: 12px;
}

/* Cards & Containers */
QFrame#Card, QFrame#StatsCard, QFrame#PreviewCard {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(255, 255, 255, 252),
        stop:0.6 rgba(250, 252, 255, 248),
        stop:1 rgba(243, 247, 254, 252)
    );
    border: 1.8px solid #D2DCED;
    border-top: 2.2px solid #F6AE2D;
    border-radius: 20px;
}

/* Buttons (Tactile 3D Retro Pill — border-bottom ledge) */
QPushButton {
    font-weight: 700;
    font-size: 13px;
    border-radius: 20px;
    padding: 0 22px;
    min-height: 40px;
    max-height: 40px;
    border: 1.5px solid #CAD7EC;
    border-bottom: 4px solid #B0C4DE;
    background-color: #FFFFFF;
    color: #1A283E;
}

QPushButton:hover {
    background-color: #F1F4FA;
    border-color: #3A86FF;
    border-bottom-color: #B0C4DE;
}

QPushButton:pressed {
    border-bottom: 1.5px solid #B0C4DE;
    padding-top: 3px;
}

/* Primary Action Button (Cobalt Blue 3D Pill - like "Розминка") */
QPushButton#PrimaryButton, QPushButton#RecognizeBtn {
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

QPushButton#PrimaryButton:hover, QPushButton#RecognizeBtn:hover {
    background-color: #3B82F6;
    border-color: #2563EB;
    border-bottom-color: #172554;
}

QPushButton#PrimaryButton:pressed, QPushButton#RecognizeBtn:pressed {
    border-bottom: 2px solid #172554;
    padding-top: 3px;
}

/* Secondary Action Button (Warm Cream / Amber 3D Pill - like "Скинути таймер") */
QPushButton#SecondaryButton, QPushButton#SuccessButton {
    background-color: #FFF8DE;
    color: #1E3A8A;
    border: 2px solid #F59E0B;
    border-bottom: 5px solid #D97706;
    border-radius: 20px;
    font-weight: 800;
    font-size: 13px;
    padding: 0 22px;
    min-height: 40px;
    max-height: 40px;
}
QPushButton#SecondaryButton:hover, QPushButton#SuccessButton:hover {
    background-color: #FFF3C4;
    border-color: #F59E0B;
    border-bottom-color: #D97706;
}
QPushButton#SecondaryButton:pressed, QPushButton#SuccessButton:pressed {
    border-bottom: 2px solid #D97706;
    padding-top: 3px;
}

/* Danger Button (Retro Coral Pink 3D Pill) */
QPushButton#DangerButton, QPushButton#DeleteBtn {
    background-color: #E64980;
    color: #FFFFFF;
    border: 1.5px solid #C2255C;
    border-bottom: 5px solid #881337;
    border-radius: 20px;
    font-weight: 800;
    font-size: 13px;
    padding: 0 22px;
    min-height: 40px;
    max-height: 40px;
}
QPushButton#DangerButton:hover, QPushButton#DeleteBtn:hover {
    background-color: #F06595;
    border-color: #E64980;
    border-bottom-color: #881337;
}
QPushButton#DangerButton:pressed, QPushButton#DeleteBtn:pressed {
    border-bottom: 1.5px solid #881337;
    padding-top: 3px;
}

/* Mode Switcher */
QFrame#ModeSwitcher {
    background: #EAF0FA;
    border: 1.5px solid #D2DCED;
    border-top: 1.8px solid #FFFFFF;
    border-radius: 20px;
    padding: 3px;
}

QPushButton#ModeActive {
    background-color: #E86A33;
    color: #FFFFFF;
    border: 1.5px solid #D3541E;
    border-bottom: 4px solid #9A3412;
    border-radius: 18px;
    font-weight: 800;
    font-size: 12.5px;
    padding: 0 20px;
    min-height: 34px;
    max-height: 34px;
}

QPushButton#ModeInactive {
    background: transparent;
    color: #4B638A;
    border: none;
    font-weight: 700;
    font-size: 12.5px;
    padding: 7px 20px;
    border-radius: 18px;
}

QPushButton#ModeInactive:hover {
    color: #1A283E;
    background-color: #DEE7F6;
}

/* Form Inputs */
QLineEdit, QDateEdit, QSpinBox, QDoubleSpinBox {
    background-color: #FFFFFF;
    color: #1A283E;
    border: 1.5px solid #D2DCED;
    border-top: 1.8px solid #FFFFFF;
    border-radius: 14px;
    padding: 8px 14px;
    font-size: 13px;
    selection-background-color: #3A86FF;
    selection-color: #FFFFFF;
}

QLineEdit:focus, QDateEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 2px solid #E86A33;
    border-top: 2px solid #F6AE2D;
    background-color: #FFFEFA;
}

/* ComboBox */
QComboBox {
    background-color: #F1F4FA;
    color: #1A283E;
    border: 1.5px solid #CAD7EC;
    border-radius: 18px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 600;
}

QComboBox:focus, QComboBox:on {
    border: 2px solid #E86A33;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 28px;
    border-left: 1px solid #D2DCED;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    color: #1A283E;
    border: 1.5px solid #D2DCED;
    border-top: 1.8px solid #F6AE2D;
    border-radius: 14px;
    selection-background-color: #E86A33;
    selection-color: #FFFFFF;
    padding: 6px;
    outline: none;
}

/* Tables */
QTableWidget, QTableView {
    background-color: rgba(255, 255, 255, 0.9);
    alternate-background-color: rgba(243, 247, 254, 0.8);
    color: #1A283E;
    gridline-color: #E2EAF7;
    border: 1.5px solid #D2DCED;
    border-radius: 16px;
    selection-background-color: rgba(58, 134, 255, 0.25);
    selection-color: #1A283E;
    font-size: 12.5px;
}

QHeaderView::section {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #FFFFFF,
        stop:1 #EAF0FA
    );
    color: #E86A33;
    font-weight: 800;
    font-size: 11.5px;
    border: none;
    border-right: 1px solid #D2DCED;
    border-bottom: 2px solid #D2DCED;
    padding: 8px 10px;
    letter-spacing: 0.5px;
}

/* ScrollBars */
QScrollBar:vertical {
    background: #F1F4FA;
    width: 10px;
    border-radius: 5px;
    margin: 2px;
}

QScrollBar::handle:vertical {
    background: #CAD7EC;
    min-height: 24px;
    border-radius: 5px;
}

QScrollBar::handle:vertical:hover {
    background: #E86A33;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
"""

DARK_STYLESHEET = _RAW_DARK_STYLESHEET.replace("__SYSTEM_FONT__", FONT_FAMILY)
LIGHT_STYLESHEET = _RAW_LIGHT_STYLESHEET.replace("__SYSTEM_FONT__", FONT_FAMILY)
