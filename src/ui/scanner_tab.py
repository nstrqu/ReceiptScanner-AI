# -*- coding: utf-8 -*-
"""
Scanner & Manual Entry Tab.
Supports:
  1. Photo / Camera Mode: YOLO Layout Analysis & EasyOCR.
  2. Manual Entry Mode: Type receipt details directly by hand.
  3. Clean FinTech workspace card.
  4. Non-clipped modern toolbar and action buttons.
"""
import cv2
import numpy as np
from pathlib import Path
from datetime import datetime
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFileDialog, QFrame, QTableWidget,
    QTableWidgetItem, QHeaderView, QLineEdit, QComboBox,
    QDateEdit, QDoubleSpinBox, QProgressBar, QGridLayout,
    QScrollArea, QSizePolicy
)
from src.ui.message_box import CustomMessageBox

from src.core.image_utils import imread_unicode, imwrite_unicode
from src.core.receipt_detector import ReceiptDetector
from src.core.layout_analyzer import LayoutAnalyzer
from src.core.ocr_engine import OCREngine
from src.core.receipt_parser import ReceiptParser
from src.ui.icons import get_icon


class ProcessingWorker(QThread):
    finished_signal = Signal(dict)
    error_signal = Signal(str)
    progress_signal = Signal(str, int)

    def __init__(self, image_path: str):
        super().__init__()
        self.image_path = image_path

    def run(self):
        try:
            self.progress_signal.emit("Завантаження зображення...", 15)
            img = imread_unicode(self.image_path)
            if img is None:
                self.error_signal.emit("Не вдалося відкрити файл зображення.")
                return

            self.progress_signal.emit("Пошук та вирівнювання чека...", 35)
            detector = ReceiptDetector()
            det_res = detector.detect_and_warp(img)
            warped = det_res["warped"]

            self.progress_signal.emit("Аналіз структури чека...", 55)
            analyzer = LayoutAnalyzer()
            layout_res = analyzer.analyze_layout(warped)

            self.progress_signal.emit("Розпізнавання тексту та товарів...", 75)
            ocr_engine = OCREngine()
            ocr_res = ocr_engine.recognize_full(warped)

            self.progress_signal.emit("Обробка товарів та сум...", 90)
            parser = ReceiptParser()
            parsed_data = parser.parse(layout_res, ocr_res)

            result = {
                "detector_res": det_res,
                "layout_res": layout_res,
                "ocr_res": ocr_res,
                "parsed_data": parsed_data,
                "image_path": self.image_path
            }
            self.finished_signal.emit(result)
        except Exception as e:
            self.error_signal.emit(f"Помилка обробки: {str(e)}")


class ScannerTab(QWidget):
    receipt_saved_signal = Signal()

    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.current_image_path = ""
        self.current_result = None
        self.current_mode = "photo"  # "photo" (default) or "manual"
        self._block_table_signals = False
        self.is_dark = True
        self._themed_labels = []

        self.init_ui()

    def set_theme(self, is_dark: bool):
        """Re-apply theme-dependent inline styles."""
        self.is_dark = is_dark
        orange = "#E86A33"
        yellow = "#F6AE2D" if is_dark else "#F59E0B"
        subtext = "#A6BFDC" if is_dark else "#5A749A"
        sep_color = "#2B426B" if is_dark else "#D2DCED"
        placeholder_color = "#8CA8CE" if is_dark else "#5A749A"
        preview_bg = "rgba(13, 22, 40, 0.75)" if is_dark else "rgba(255, 255, 255, 0.92)"
        preview_border = "#2B426B" if is_dark else "#CAD7EC"

        # Update separator
        self._sep.setStyleSheet(f"background-color: {sep_color}; max-width: 1px;")

        # Update all accent-colored labels
        for lbl, style_type in self._themed_labels:
            if style_type == "accent_title":
                lbl.setStyleSheet(f"font-weight: 800; font-size: 14px; color: {yellow};")
            elif style_type == "accent_emerald":
                lbl.setStyleSheet(f"font-weight: 800; font-size: 13.5px; color: {orange};")
            elif style_type == "subtext":
                lbl.setStyleSheet(f"color: {subtext}; font-size: 13px;")
            elif style_type == "subtext_bold":
                lbl.setStyleSheet(f"font-size: 12px; font-weight: bold; color: {subtext};")
            elif style_type == "manual_banner":
                lbl.setStyleSheet(f"color: {orange}; font-size: 13px; font-weight: 700;")

        # Update preview placeholders
        self.lbl_orig_img.setStyleSheet(
            f"background-color: {preview_bg}; border: 1.5px dashed {preview_border}; border-radius: 18px; color: {placeholder_color}; font-size: 13px; line-height: 1.5;"
        )
        self.lbl_annotated_img.setStyleSheet(
            f"background-color: {preview_bg}; border: 1.5px dashed {preview_border}; border-radius: 18px; color: {placeholder_color}; font-size: 13px; line-height: 1.5;"
        )

        # Update button icons
        self.btn_load.setIcon(get_icon("upload", orange, 15))
        self.btn_camera.setIcon(get_icon("camera", orange, 15))
        self.btn_clear_manual.setIcon(get_icon("refresh", orange, 15))
        self.btn_add_item.setIcon(get_icon("plus", orange, 14))
        self.set_mode(self.current_mode)

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(12, 10, 12, 12)
        main_layout.setSpacing(10)

        # -------------------------------------------------------------
        # 1. TOP TOOLBAR CARD (Distinct Header Frame, Never Clipped)
        # -------------------------------------------------------------
        self.toolbar_card = QFrame()
        self.toolbar_card.setObjectName("ToolbarCard")
        toolbar_layout = QHBoxLayout(self.toolbar_card)
        toolbar_layout.setContentsMargins(14, 10, 14, 10)
        toolbar_layout.setSpacing(12)

        # Mode Switcher (Segmented Control)
        mode_box = QWidget()
        mode_box.setObjectName("ModeContainer")
        m_layout = QHBoxLayout(mode_box)
        m_layout.setContentsMargins(3, 3, 3, 3)
        m_layout.setSpacing(4)

        self.btn_mode_photo = QPushButton("Режим фото")
        self.btn_mode_photo.setIcon(get_icon("camera", "#FFFFFF", 15))
        self.btn_mode_photo.setObjectName("ModeActive")
        self.btn_mode_photo.setCursor(Qt.PointingHandCursor)
        self.btn_mode_photo.setMinimumHeight(34)
        self.btn_mode_photo.clicked.connect(lambda: self.set_mode("photo"))
        m_layout.addWidget(self.btn_mode_photo)

        self.btn_mode_manual = QPushButton("Ручне введення")
        self.btn_mode_manual.setIcon(get_icon("edit", "#94A3B8", 15))
        self.btn_mode_manual.setObjectName("ModeInactive")
        self.btn_mode_manual.setCursor(Qt.PointingHandCursor)
        self.btn_mode_manual.setMinimumHeight(34)
        self.btn_mode_manual.clicked.connect(lambda: self.set_mode("manual"))
        m_layout.addWidget(self.btn_mode_manual)

        toolbar_layout.addWidget(mode_box)

        # Separator line in toolbar
        self._sep = QFrame()
        self._sep.setFrameShape(QFrame.VLine)
        self._sep.setStyleSheet("background-color: #2D253D; max-width: 1px;")
        toolbar_layout.addWidget(self._sep)

        # Photo Mode Buttons Container
        self.photo_tools_widget = QWidget()
        pt_layout = QHBoxLayout(self.photo_tools_widget)
        pt_layout.setContentsMargins(0, 0, 0, 0)
        pt_layout.setSpacing(8)

        self.btn_load = QPushButton("Завантажити чек")
        self.btn_load.setIcon(get_icon("upload", "#E07A65", 15))
        self.btn_load.setMinimumHeight(36)
        self.btn_load.clicked.connect(self.on_load_image)
        pt_layout.addWidget(self.btn_load)

        self.btn_camera = QPushButton("Веб-камера")
        self.btn_camera.setIcon(get_icon("camera", "#E07A65", 15))
        self.btn_camera.setMinimumHeight(36)
        self.btn_camera.clicked.connect(self.on_camera_capture)
        pt_layout.addWidget(self.btn_camera)

        pt_layout.addStretch()

        self.btn_process = QPushButton("Розпізнати чек")
        self.btn_process.setIcon(get_icon("process", "#FFFFFF", 15))
        self.btn_process.setObjectName("PrimaryButton")
        self.btn_process.setMinimumHeight(36)
        self.btn_process.setEnabled(False)
        self.btn_process.clicked.connect(self.on_process)
        pt_layout.addWidget(self.btn_process)

        toolbar_layout.addWidget(self.photo_tools_widget, 1)

        # Manual Mode Buttons Container
        self.manual_tools_widget = QWidget()
        mt_layout = QHBoxLayout(self.manual_tools_widget)
        mt_layout.setContentsMargins(0, 0, 0, 0)
        mt_layout.setSpacing(8)

        self.btn_clear_manual = QPushButton("Очистити форму")
        self.btn_clear_manual.setIcon(get_icon("refresh", "#E07A65", 15))
        self.btn_clear_manual.setMinimumHeight(36)
        self.btn_clear_manual.clicked.connect(self.on_clear_form)
        mt_layout.addWidget(self.btn_clear_manual)

        lbl_manual_info = QLabel("Введіть магазин, дату, суму та позиції товарів вручну")
        lbl_manual_info.setStyleSheet("color: #A89FBD; font-size: 13px;")
        self._themed_labels.append((lbl_manual_info, "subtext"))
        mt_layout.addWidget(lbl_manual_info)

        mt_layout.addStretch()
        self.manual_tools_widget.setVisible(False)
        toolbar_layout.addWidget(self.manual_tools_widget, 1)

        main_layout.addWidget(self.toolbar_card)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)

        # -------------------------------------------------------------
        # 2. SCROLLABLE RECEIPT WORKSPACE (Distinct Lighter Surface)
        # -------------------------------------------------------------
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.NoFrame)
        self.scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        scroll_content = QWidget()
        scroll_content_layout = QVBoxLayout(scroll_content)
        scroll_content_layout.setContentsMargins(0, 4, 4, 8)
        scroll_content_layout.setSpacing(10)

        # RECEIPT WORKSPACE CARD
        self.workspace_card = QFrame()
        self.workspace_card.setObjectName("ReceiptWorkspace")
        ws_layout = QVBoxLayout(self.workspace_card)
        ws_layout.setContentsMargins(18, 16, 18, 18)
        ws_layout.setSpacing(14)

        # Previews Section (Photo Mode only)
        self.preview_container = QWidget()
        prev_layout = QVBoxLayout(self.preview_container)
        prev_layout.setContentsMargins(0, 0, 0, 0)
        prev_layout.setSpacing(8)

        preview_header = QHBoxLayout()
        lbl_preview_title = QLabel("Попередній перегляд чека:")
        lbl_preview_title.setStyleSheet("font-weight: 700; font-size: 14px; color: #E07A65;")
        self._themed_labels.append((lbl_preview_title, "accent_title"))
        preview_header.addWidget(lbl_preview_title)
        preview_header.addStretch()

        self.btn_toggle_preview = QPushButton("Згорнути прев'ю")
        self.btn_toggle_preview.setStyleSheet("font-size: 12px; padding: 5px 16px; border-radius: 16px;")
        self.btn_toggle_preview.clicked.connect(self.on_toggle_preview)
        preview_header.addWidget(self.btn_toggle_preview)
        prev_layout.addLayout(preview_header)

        self.box_previews = QWidget()
        previews_h = QHBoxLayout(self.box_previews)
        previews_h.setContentsMargins(0, 0, 0, 0)
        previews_h.setSpacing(12)

        # Left Preview: Original Image
        f_left = QFrame()
        f_left.setObjectName("CardFrame")
        vl_left = QVBoxLayout(f_left)
        vl_left.setContentsMargins(12, 10, 12, 10)
        vl_left.setSpacing(8)
        lbl_orig_title = QLabel("Оригінал / Вирівняний чек")
        lbl_orig_title.setAlignment(Qt.AlignCenter)
        lbl_orig_title.setStyleSheet("font-size: 12px; font-weight: bold; color: #A89FBD;")
        self._themed_labels.append((lbl_orig_title, "subtext_bold"))
        vl_left.addWidget(lbl_orig_title)

        self.lbl_orig_img = QLabel("Зображення не завантажено\n\n(Оберіть файл, зразок або увімкніть камеру)")
        self.lbl_orig_img.setAlignment(Qt.AlignCenter)
        self.lbl_orig_img.setMinimumHeight(240)
        self.lbl_orig_img.setStyleSheet("background-color: #0A090D; border: 1.5px dashed #2D253D; border-radius: 10px; color: #6E6285;")
        vl_left.addWidget(self.lbl_orig_img)
        previews_h.addWidget(f_left)

        # Right Preview: Annotated Layout
        f_right = QFrame()
        f_right.setObjectName("CardFrame")
        vl_right = QVBoxLayout(f_right)
        vl_right.setContentsMargins(12, 10, 12, 10)
        vl_right.setSpacing(8)
        lbl_annotated_title = QLabel("Розпізнані зони чека")
        lbl_annotated_title.setAlignment(Qt.AlignCenter)
        lbl_annotated_title.setStyleSheet("font-size: 12px; font-weight: bold; color: #A89FBD;")
        self._themed_labels.append((lbl_annotated_title, "subtext_bold"))
        vl_right.addWidget(lbl_annotated_title)

        self.lbl_annotated_img = QLabel("Результат з'явиться після розпізнавання")
        self.lbl_annotated_img.setAlignment(Qt.AlignCenter)
        self.lbl_annotated_img.setMinimumHeight(240)
        self.lbl_annotated_img.setStyleSheet("background-color: #0A090D; border: 1.5px dashed #2D253D; border-radius: 10px; color: #6E6285;")
        vl_right.addWidget(self.lbl_annotated_img)
        previews_h.addWidget(f_right)

        prev_layout.addWidget(self.box_previews)
        ws_layout.addWidget(self.preview_container)

        # Manual Mode Banner
        self.manual_banner = QFrame()
        self.manual_banner.setObjectName("CardFrame")
        mb_layout = QHBoxLayout(self.manual_banner)
        mb_layout.setContentsMargins(14, 10, 14, 10)
        lbl_mb = QLabel("<b>Режим ручного введення:</b> заповніть реквізити чека нижче, додайте позиції покупок та збережіть чек.")
        lbl_mb.setStyleSheet("color: #E07A65; font-size: 13px;")
        self._themed_labels.append((lbl_mb, "manual_banner"))
        mb_layout.addWidget(lbl_mb)
        self.manual_banner.setVisible(False)
        ws_layout.addWidget(self.manual_banner)

        # Empty Photo State Card (Photo Mode only, shown when no receipt photo is loaded)
        self.empty_photo_card = QFrame()
        self.empty_photo_card.setObjectName("CardFrame")
        ep_layout = QVBoxLayout(self.empty_photo_card)
        ep_layout.setContentsMargins(24, 28, 24, 28)
        ep_layout.setSpacing(12)
        ep_layout.setAlignment(Qt.AlignCenter)

        self.lbl_ep_title = QLabel("Чек ще не завантажено")
        self.lbl_ep_title.setAlignment(Qt.AlignCenter)
        self.lbl_ep_title.setStyleSheet("font-size: 15px; font-weight: 700; color: #E07A65;")
        self._themed_labels.append((self.lbl_ep_title, "accent_title"))
        ep_layout.addWidget(self.lbl_ep_title)

        self.lbl_ep_desc = QLabel(
            "Завантажте фото чека або зробіть знімок камерою для автоматичного розпізнавання реквізитів та товарних позицій.\n"
            "Поки фото не завантажено, редагування форми заблоковано. Якщо ви бажаєте ввести дані без фото — оберіть «Ручне введення» вгорі."
        )
        self.lbl_ep_desc.setAlignment(Qt.AlignCenter)
        self.lbl_ep_desc.setWordWrap(True)
        self.lbl_ep_desc.setStyleSheet("color: #94A3B8; font-size: 13px; line-height: 1.5;")
        self._themed_labels.append((self.lbl_ep_desc, "subtext"))
        ep_layout.addWidget(self.lbl_ep_desc)

        ws_layout.addWidget(self.empty_photo_card)

        # -------------------------------------------------------------
        # Data Entry Section Widget (Form + Table + Save Button)
        # -------------------------------------------------------------
        self.data_section_widget = QWidget()
        ds_layout = QVBoxLayout(self.data_section_widget)
        ds_layout.setContentsMargins(0, 0, 0, 0)
        ds_layout.setSpacing(14)

        # Form Fields Grid
        form_title = QLabel("Основні реквізити чека:")
        form_title.setStyleSheet("font-weight: 700; font-size: 14px; color: #E07A65;")
        self._themed_labels.append((form_title, "accent_title"))
        ds_layout.addWidget(form_title)

        form_grid = QGridLayout()
        form_grid.setContentsMargins(0, 0, 0, 0)
        form_grid.setHorizontalSpacing(14)
        form_grid.setVerticalSpacing(10)

        lbl_store = QLabel("Магазин / Заклад:")
        lbl_store.setStyleSheet("font-weight: 600;")
        form_grid.addWidget(lbl_store, 0, 0)
        self.edit_store = QLineEdit()
        self.edit_store.setPlaceholderText("Наприклад: Сільпо, АТБ, Аптека")
        form_grid.addWidget(self.edit_store, 0, 1)

        lbl_date = QLabel("Дата операції:")
        lbl_date.setStyleSheet("font-weight: 600;")
        form_grid.addWidget(lbl_date, 0, 2)
        self.edit_date = QDateEdit()
        self.edit_date.setCalendarPopup(True)
        self.edit_date.setDisplayFormat("dd.MM.yyyy")
        self.edit_date.setDate(datetime.now().date())
        form_grid.addWidget(self.edit_date, 0, 3)

        lbl_time = QLabel("Час:")
        lbl_time.setStyleSheet("font-weight: 600;")
        form_grid.addWidget(lbl_time, 0, 4)
        self.edit_time = QLineEdit()
        self.edit_time.setPlaceholderText("HH:MM")
        self.edit_time.setText(datetime.now().strftime("%H:%M"))
        form_grid.addWidget(self.edit_time, 0, 5)

        lbl_cat = QLabel("Категорія:")
        lbl_cat.setStyleSheet("font-weight: 600;")
        form_grid.addWidget(lbl_cat, 1, 0)
        self.cb_category = QComboBox()
        self.load_categories()
        form_grid.addWidget(self.cb_category, 1, 1)

        lbl_fn = QLabel("Фіскальний номер:")
        lbl_fn.setStyleSheet("font-weight: 600;")
        form_grid.addWidget(lbl_fn, 1, 2)
        self.edit_fn = QLineEdit()
        self.edit_fn.setPlaceholderText("ФН чека (необов'язково)")
        form_grid.addWidget(self.edit_fn, 1, 3)

        self._lbl_total = QLabel("Загальна сума (грн):")
        self._lbl_total.setStyleSheet("font-weight: 800; font-size: 13px; color: #E07A65;")
        self._themed_labels.append((self._lbl_total, "accent_emerald"))
        form_grid.addWidget(self._lbl_total, 1, 4)
        self.spin_total = QDoubleSpinBox()
        self.spin_total.setRange(0.0, 999999.99)
        self.spin_total.setDecimals(2)
        self.spin_total.setSingleStep(10.0)
        self.spin_total.setValue(0.0)
        form_grid.addWidget(self.spin_total, 1, 5)

        ds_layout.addLayout(form_grid)

        # Items Table Header Row
        table_header = QHBoxLayout()
        self._lbl_table_title = QLabel("Товарні позиції чека:")
        self._lbl_table_title.setStyleSheet("font-weight: 700; font-size: 14px; color: #E07A65;")
        self._themed_labels.append((self._lbl_table_title, "accent_title"))
        table_header.addWidget(self._lbl_table_title)
        table_header.addStretch()

        self.btn_add_item = QPushButton("Додати позицію")
        self.btn_add_item.setIcon(get_icon("plus", "#E07A65", 14))
        self.btn_add_item.clicked.connect(self.on_add_item_row)
        self.btn_del_item = QPushButton("Видалити рядок")
        self.btn_del_item.setIcon(get_icon("trash", "#EF4444", 14))
        self.btn_del_item.clicked.connect(self.on_delete_item_row)

        table_header.addWidget(self.btn_add_item)
        table_header.addWidget(self.btn_del_item)
        ds_layout.addLayout(table_header)

        # Table Widget
        self.table_items = QTableWidget(0, 5)
        self.table_items.setMinimumHeight(220)
        self.table_items.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.MinimumExpanding)
        self.table_items.setHorizontalHeaderLabels([
            "Назва товару", "Кількість", "Ціна за од. (грн)", "Сума (грн)", "Категорія"
        ])
        self.table_items.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table_items.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table_items.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table_items.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table_items.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.table_items.itemChanged.connect(self.on_table_item_changed)
        ds_layout.addWidget(self.table_items)

        # Bottom Save Button Row
        bottom_bar = QHBoxLayout()
        bottom_bar.setContentsMargins(0, 6, 0, 0)
        bottom_bar.addStretch()

        self.btn_save = QPushButton("Зберегти чек у базі даних")
        self.btn_save.setIcon(get_icon("save", "#FFFFFF", 16))
        self.btn_save.setObjectName("PrimaryButton")
        self.btn_save.setMinimumHeight(42)
        self.btn_save.setMinimumWidth(260)
        self.btn_save.clicked.connect(self.on_save_receipt)
        self.btn_save.setEnabled(False)
        bottom_bar.addWidget(self.btn_save)

        ds_layout.addLayout(bottom_bar)

        ws_layout.addWidget(self.data_section_widget)

        scroll_content_layout.addWidget(self.workspace_card)
        self.scroll_area.setWidget(scroll_content)
        main_layout.addWidget(self.scroll_area)

        # Initial data entry visibility based on mode & photo presence
        self._update_data_section_visibility()

    def _update_data_section_visibility(self):
        """Toggle data entry form & table visibility based on current mode and receipt presence."""
        if self.current_mode == "photo":
            has_photo = bool(self.current_image_path)
            self.empty_photo_card.setVisible(not has_photo)
            self.data_section_widget.setVisible(has_photo)
        else:  # manual mode
            self.empty_photo_card.setVisible(False)
            self.data_section_widget.setVisible(True)

    # ----------------- MODE SWITCHING -----------------

    def set_mode(self, mode: str):
        """Switch between 'photo' mode and 'manual' mode."""
        self.current_mode = mode
        active_color = "#FFFFFF"
        inactive_color = "#94A3B8" if self.is_dark else "#64748B"

        if mode == "photo":
            self.btn_mode_photo.setObjectName("ModeActive")
            self.btn_mode_manual.setObjectName("ModeInactive")
            self.btn_mode_photo.setIcon(get_icon("camera", active_color, 15))
            self.btn_mode_manual.setIcon(get_icon("edit", inactive_color, 15))
            self.photo_tools_widget.setVisible(True)
            self.manual_tools_widget.setVisible(False)
            self.preview_container.setVisible(True)
            self.manual_banner.setVisible(False)
            self.btn_save.setEnabled(self.current_result is not None)
        else:
            self.btn_mode_photo.setObjectName("ModeInactive")
            self.btn_mode_manual.setObjectName("ModeActive")
            self.btn_mode_photo.setIcon(get_icon("camera", inactive_color, 15))
            self.btn_mode_manual.setIcon(get_icon("edit", active_color, 15))
            self.photo_tools_widget.setVisible(False)
            self.manual_tools_widget.setVisible(True)
            self.preview_container.setVisible(False)
            self.manual_banner.setVisible(True)
            self.btn_save.setEnabled(self.spin_total.value() > 0 or self.table_items.rowCount() > 0)

        for btn in (self.btn_mode_photo, self.btn_mode_manual):
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        # Refresh styles for mode buttons
        self.btn_mode_photo.style().unpolish(self.btn_mode_photo)
        self.btn_mode_photo.style().polish(self.btn_mode_photo)
        self.btn_mode_manual.style().unpolish(self.btn_mode_manual)
        self.btn_mode_manual.style().polish(self.btn_mode_manual)

        self._update_data_section_visibility()

    def on_clear_form(self):
        """Reset the form and table for a fresh manual or photo entry."""
        self.edit_store.clear()
        self.edit_fn.clear()
        self.edit_date.setDate(datetime.now().date())
        self.edit_time.setText(datetime.now().strftime("%H:%M"))
        self.spin_total.setValue(0.0)
        self._block_table_signals = True
        self.table_items.setRowCount(0)
        self._block_table_signals = False
        self.current_result = None
        self.current_image_path = ""
        self.lbl_orig_img.setText("Зображення не завантажено\n\n(Оберіть файл, зразок або увімкніть камеру)")
        self.lbl_annotated_img.setText("Результат з'явиться після розпізнавання")
        self.btn_process.setEnabled(False)
        self.btn_save.setEnabled(False)
        self._update_data_section_visibility()

    # ----------------- DATA & LOGIC -----------------

    def load_categories(self):
        self.cb_category.clear()
        cats = self.db.get_categories()
        for c in cats:
            self.cb_category.addItem(c['name'], c['name'])

    def on_toggle_preview(self):
        if self.box_previews.isVisible():
            self.box_previews.setVisible(False)
            self.btn_toggle_preview.setText("Розгорнути прев'ю")
        else:
            self.box_previews.setVisible(True)
            self.btn_toggle_preview.setText("Згорнути прев'ю")

    def on_load_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Оберіть зображення чека", "",
            "Зображення (*.png *.jpg *.jpeg *.bmp *.webp);;Усі файли (*.*)"
        )
        if path:
            self._load_file(path)

    def on_load_sample(self):
        samples_dir = Path(__file__).resolve().parent.parent.parent / "data" / "samples"
        sample_files = list(samples_dir.glob("*.jpg")) + list(samples_dir.glob("*.png"))
        if not sample_files:
            CustomMessageBox.information(self, "Інфо", "Папка зразків порожня.")
            return

        import random
        chosen = random.choice(sample_files)
        self._load_file(str(chosen))

    def on_camera_capture(self):
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            CustomMessageBox.critical(self, "Помилка", "Не вдалося отримати доступ до веб-камери.")
            return

        ret, frame = cap.read()
        cap.release()
        if not ret:
            CustomMessageBox.critical(self, "Помилка", "Не вдалося отримати кадр з камери.")
            return

        save_dir = Path(__file__).resolve().parent.parent.parent / "data" / "receipts"
        save_dir.mkdir(parents=True, exist_ok=True)
        filename = f"cam_{int(datetime.now().timestamp())}.jpg"
        save_path = str(save_dir / filename)
        imwrite_unicode(save_path, frame)
        self._load_file(save_path)

    def _load_file(self, path: str):
        self.current_image_path = path
        img = imread_unicode(path)
        if img is not None:
            self._display_cv_image(img, self.lbl_orig_img)
            self.lbl_annotated_img.setText("Натисніть «Розпізнати чек» для аналізу")
            self.btn_process.setEnabled(True)
            self.btn_save.setEnabled(False)
            self._update_data_section_visibility()

    def _display_cv_image(self, cv_img: np.ndarray, target_label: QLabel):
        rgb_img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_img.shape
        bytes_per_line = ch * w
        q_img = QImage(rgb_img.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pix = QPixmap.fromImage(q_img)
        scaled_pix = pix.scaled(target_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        target_label.setPixmap(scaled_pix)

    def on_process(self):
        if not self.current_image_path:
            return

        self.btn_process.setEnabled(False)
        self.btn_load.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(5)
        self.progress_bar.setFormat("Ініціалізація нейромереж... (5%)")

        self.worker = ProcessingWorker(self.current_image_path)
        self.worker.progress_signal.connect(self.on_worker_progress)
        self.worker.finished_signal.connect(self.on_worker_finished)
        self.worker.error_signal.connect(self.on_worker_error)
        self.worker.start()

    def on_worker_progress(self, msg: str, val: int):
        self.progress_bar.setValue(val)
        self.progress_bar.setFormat(f"{msg} ({val}%)")

    def on_worker_error(self, err: str):
        self.progress_bar.setVisible(False)
        self.btn_process.setEnabled(True)
        self.btn_load.setEnabled(True)
        CustomMessageBox.critical(self, "Помилка", err)

    def on_worker_finished(self, result: dict):
        self.progress_bar.setVisible(False)
        self.btn_process.setEnabled(True)
        self.btn_load.setEnabled(True)
        self.btn_save.setEnabled(True)
        self.current_result = result

        det_img = result.get("detector_res", {}).get("annotated")
        if det_img is not None:
            self._display_cv_image(det_img, self.lbl_orig_img)

        layout_img = result.get("layout_res", {}).get("annotated_image")
        if layout_img is not None:
            self._display_cv_image(layout_img, self.lbl_annotated_img)

        data = result.get("parsed_data", {})
        if not data.get("is_receipt", True):
            CustomMessageBox.warning(
                self, "Увага: Не чек",
                "Зображення не містить типових фіскальних ознак чека.\n"
                "Будь ласка, перевірте правильність завантаженого зображення."
            )

        self.edit_store.setText(data.get("store_name", ""))
        self.edit_fn.setText(data.get("fiscal_number", ""))
        self.edit_time.setText(data.get("time", datetime.now().strftime("%H:%M")))
        self.spin_total.setValue(float(data.get("total_amount", 0.0)))

        try:
            d_parts = data.get("date", "").split("-")
            if len(d_parts) == 3:
                self.edit_date.setDate(datetime(int(d_parts[0]), int(d_parts[1]), int(d_parts[2])).date())
        except Exception:
            pass

        cat = data.get("category", "")
        idx = self.cb_category.findData(cat)
        if idx >= 0:
            self.cb_category.setCurrentIndex(idx)

        # Fill Items Table
        items = data.get("items", [])
        self._block_table_signals = True
        self.table_items.setRowCount(0)
        for it in items:
            row = self.table_items.rowCount()
            self.table_items.insertRow(row)
            self.table_items.setItem(row, 0, QTableWidgetItem(str(it.get('name', ''))))
            self.table_items.setItem(row, 1, QTableWidgetItem(str(it.get('quantity', 1.0))))
            self.table_items.setItem(row, 2, QTableWidgetItem(f"{float(it.get('unit_price', 0.0)):.2f}"))
            self.table_items.setItem(row, 3, QTableWidgetItem(f"{float(it.get('total_price', 0.0)):.2f}"))
            self.table_items.setItem(row, 4, QTableWidgetItem(str(it.get('category', self.cb_category.currentText()))))
        self._block_table_signals = False

    def on_add_item_row(self):
        row = self.table_items.rowCount()
        self._block_table_signals = True
        self.table_items.insertRow(row)
        self.table_items.setItem(row, 0, QTableWidgetItem("Новий товар"))
        self.table_items.setItem(row, 1, QTableWidgetItem("1.0"))
        self.table_items.setItem(row, 2, QTableWidgetItem("0.00"))
        self.table_items.setItem(row, 3, QTableWidgetItem("0.00"))
        self.table_items.setItem(row, 4, QTableWidgetItem(self.cb_category.currentText()))
        self._block_table_signals = False
        if self.current_mode == "manual":
            self.btn_save.setEnabled(True)

    def on_delete_item_row(self):
        curr = self.table_items.currentRow()
        if curr >= 0:
            self.table_items.removeRow(curr)
            self._recalculate_total()
        if self.current_mode == "manual":
            self.btn_save.setEnabled(self.spin_total.value() > 0 or self.table_items.rowCount() > 0)

    def on_table_item_changed(self, item: QTableWidgetItem):
        if self._block_table_signals:
            return

        row = item.row()
        col = item.column()

        # Recalculate row total if quantity (1) or unit_price (2) changed
        if col in (1, 2):
            try:
                qty_item = self.table_items.item(row, 1)
                price_item = self.table_items.item(row, 2)
                qty = float(qty_item.text()) if qty_item else 1.0
                price = float(price_item.text()) if price_item else 0.0
                total = round(qty * price, 2)

                self._block_table_signals = True
                self.table_items.setItem(row, 3, QTableWidgetItem(f"{total:.2f}"))
                self._block_table_signals = False
            except Exception:
                pass
            self._recalculate_total()

    def _recalculate_total(self):
        """Sum up all row totals and update spin_total."""
        calc_sum = 0.0
        for r in range(self.table_items.rowCount()):
            try:
                tot_item = self.table_items.item(r, 3)
                if tot_item:
                    calc_sum += float(tot_item.text())
            except Exception:
                pass
        if calc_sum > 0:
            self.spin_total.setValue(round(calc_sum, 2))

    def on_save_receipt(self):
        store = self.edit_store.text().strip()
        if not store:
            CustomMessageBox.warning(self, "Помилка валідації", "Будь ласка, введіть назву магазину або закладу.")
            self.edit_store.setFocus()
            return

        date_str = self.edit_date.date().toString("yyyy-MM-dd")
        time_str = self.edit_time.text().strip()
        total_amount = self.spin_total.value()
        category = self.cb_category.currentData() or self.cb_category.currentText()
        fn = self.edit_fn.text().strip()

        # Extract items
        items = []
        calc_total = 0.0
        for r in range(self.table_items.rowCount()):
            name = self.table_items.item(r, 0).text() if self.table_items.item(r, 0) else "Товар"
            try:
                qty = float(self.table_items.item(r, 1).text()) if self.table_items.item(r, 1) else 1.0
            except ValueError:
                qty = 1.0
            try:
                unit_price = float(self.table_items.item(r, 2).text()) if self.table_items.item(r, 2) else 0.0
            except ValueError:
                unit_price = 0.0
            try:
                tp = float(self.table_items.item(r, 3).text()) if self.table_items.item(r, 3) else (qty * unit_price)
            except ValueError:
                tp = qty * unit_price
            cat = self.table_items.item(r, 4).text() if self.table_items.item(r, 4) else category

            items.append({
                "name": name,
                "quantity": qty,
                "unit_price": unit_price,
                "total_price": tp,
                "category": cat
            })
            calc_total += tp

        if total_amount == 0.0 and calc_total > 0:
            total_amount = calc_total

        if total_amount == 0.0 and len(items) == 0:
            CustomMessageBox.warning(self, "Помилка валідації", "Введіть загальну суму або додайте хоча б один товар.")
            return

        raw_txt = ""
        if self.current_result and "parsed_data" in self.current_result:
            raw_txt = self.current_result["parsed_data"].get("raw_text", "")
        else:
            raw_txt = f"Ручне введення: {store}, {date_str}, {total_amount} грн"

        receipt_data = {
            "store_name": store,
            "date": date_str,
            "time": time_str,
            "total_amount": total_amount,
            "category": category,
            "fiscal_number": fn,
            "image_path": self.current_image_path if self.current_mode == "photo" else "",
            "raw_text": raw_txt
        }

        receipt_id = self.db.add_receipt(receipt_data, items)
        CustomMessageBox.information(self, "Успіх", f"Чек №{receipt_id} («{store}») успішно збережено в базі даних!")

        self.receipt_saved_signal.emit()
        if self.current_mode == "manual":
            self.on_clear_form()
            self.btn_save.setEnabled(False)
        else:
            self.btn_save.setEnabled(False)
