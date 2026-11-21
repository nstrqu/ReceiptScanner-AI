# -*- coding: utf-8 -*-
"""
History & Export Tab.
Allows searching receipts, reviewing items breakdown, and exporting to Excel/CSV.
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QLineEdit, QComboBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QSplitter, QFrame, QFileDialog
)

from src.analytics.reports import ReportGenerator
from src.ui.icons import get_icon
from src.ui.message_box import CustomMessageBox

class HistoryTab(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.report_gen = ReportGenerator(db_manager)
        self.is_dark = True
        self._last_selected_receipt = None
        self._themed_labels = []
        self.init_ui()

    def set_theme(self, is_dark: bool):
        self.is_dark = is_dark
        orange = "#E86A33"
        yellow = "#F6AE2D" if is_dark else "#F59E0B"
        blue = "#3A86FF" if is_dark else "#2563EB"
        subtext = "#A6BFDC" if is_dark else "#5A749A"

        self.lbl_table.setStyleSheet(f"font-weight: 800; font-size: 13.5px; color: {orange};")
        self.lbl_detail_title.setStyleSheet(f"font-weight: 800; font-size: 14px; color: {orange};")
        self.btn_export_csv.setIcon(get_icon("csv", blue, 15))

        if self._last_selected_receipt:
            self._render_meta(self._last_selected_receipt)
        else:
            self.lbl_receipt_meta.setStyleSheet(f"color: {subtext}; font-size: 12px;")

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 14)
        layout.setSpacing(12)

        # Filter & Action Toolbar
        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        self.edit_search = QLineEdit()
        self.edit_search.setPlaceholderText("Пошук за назвою або номером чека...")
        self.edit_search.textChanged.connect(self.refresh_table)
        toolbar.addWidget(self.edit_search, 2)

        self.cb_cat_filter = QComboBox()
        self.cb_cat_filter.addItem("Всі категорії")
        for cat in self.db.get_categories():
            self.cb_cat_filter.addItem(cat['name'])
        self.cb_cat_filter.currentIndexChanged.connect(self.refresh_table)
        toolbar.addWidget(self.cb_cat_filter, 1)

        self.btn_export_excel = QPushButton("Експорт в Excel")
        self.btn_export_excel.setIcon(get_icon("excel", "#FFFFFF", 15))
        self.btn_export_excel.setObjectName("SuccessButton")
        self.btn_export_excel.clicked.connect(self.on_export_excel)
        toolbar.addWidget(self.btn_export_excel)

        self.btn_export_csv = QPushButton("CSV")
        self.btn_export_csv.setIcon(get_icon("csv", "#E07A65", 15))
        self.btn_export_csv.clicked.connect(self.on_export_csv)
        toolbar.addWidget(self.btn_export_csv)

        self.btn_delete = QPushButton("Видалити")
        self.btn_delete.setIcon(get_icon("trash", "#EF4444", 15))
        self.btn_delete.setObjectName("DangerButton")
        self.btn_delete.clicked.connect(self.on_delete_receipt)
        toolbar.addWidget(self.btn_delete)

        layout.addLayout(toolbar)

        # Splitter: Receipts Table (Left) vs Detail Items (Right)
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(8)

        # Left: Receipts Table
        table_frame = QFrame()
        table_frame.setObjectName("CardFrame")
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(12, 10, 12, 12)
        table_layout.setSpacing(8)

        self.lbl_table = QLabel("Збережені фіскальні чеки")
        self.lbl_table.setStyleSheet("font-weight: 700; font-size: 13px; color: #E07A65;")
        table_layout.addWidget(self.lbl_table)

        self.table_receipts = QTableWidget(0, 6)
        self.table_receipts.setHorizontalHeaderLabels([
            "ID", "Дата", "Час", "Магазин", "Категорія", "Сума (грн)"
        ])
        self.table_receipts.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table_receipts.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table_receipts.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table_receipts.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.table_receipts.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.table_receipts.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.table_receipts.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_receipts.itemSelectionChanged.connect(self.on_receipt_selected)
        table_layout.addWidget(self.table_receipts)

        splitter.addWidget(table_frame)

        # Right: Detail Card
        detail_frame = QFrame()
        detail_frame.setObjectName("ReceiptWorkspace")
        detail_layout = QVBoxLayout(detail_frame)
        detail_layout.setContentsMargins(14, 12, 14, 14)
        detail_layout.setSpacing(10)

        self.lbl_detail_title = QLabel("Деталі чека")
        self.lbl_detail_title.setStyleSheet("font-weight: 700; font-size: 14px; color: #E07A65;")
        detail_layout.addWidget(self.lbl_detail_title)

        self.lbl_receipt_meta = QLabel("Оберіть чек у таблиці зліва для перегляду товарів.")
        self.lbl_receipt_meta.setStyleSheet("color: #94A3B8; font-size: 12px;")
        detail_layout.addWidget(self.lbl_receipt_meta)

        self.table_detail_items = QTableWidget(0, 4)
        self.table_detail_items.setHorizontalHeaderLabels([
            "Товар", "К-сть", "Ціна за од.", "Сума (грн)"
        ])
        self.table_detail_items.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table_detail_items.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table_detail_items.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table_detail_items.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        detail_layout.addWidget(self.table_detail_items)

        splitter.addWidget(detail_frame)
        splitter.setSizes([570, 410])
        layout.addWidget(splitter)

        self.refresh_table()

    def refresh_table(self):
        search = self.edit_search.text().strip()
        cat = self.cb_cat_filter.currentText()
        receipts = self.db.get_all_receipts(search=search, category=cat)

        self.table_receipts.setRowCount(0)
        self.table_receipts.clearSpans()
        if not receipts:
            self.table_receipts.setRowCount(1)
            msg = "Нічого не знайдено за вашим запитом." if search else "Збережених чеків немає. Додайте або відскануйте чек у вкладці «Сканер»."
            empty_r = QTableWidgetItem(msg)
            empty_r.setTextAlignment(Qt.AlignCenter)
            empty_r.setFlags(Qt.NoItemFlags)
            self.table_receipts.setItem(0, 0, empty_r)
            self.table_receipts.setSpan(0, 0, 1, 6)

            self.table_detail_items.setRowCount(0)
            self.table_detail_items.clearSpans()
            self.table_detail_items.setRowCount(1)
            empty_d = QTableWidgetItem("Дані про товари відсутні")
            empty_d.setTextAlignment(Qt.AlignCenter)
            empty_d.setFlags(Qt.NoItemFlags)
            self.table_detail_items.setItem(0, 0, empty_d)
            self.table_detail_items.setSpan(0, 0, 1, 4)

            self._last_selected_receipt = None
            self.lbl_receipt_meta.setText("Збережені чеки відсутні за обраними критеріями.")
            return

        self.table_detail_items.clearSpans()
        for r in receipts:
            row = self.table_receipts.rowCount()
            self.table_receipts.insertRow(row)
            self.table_receipts.setItem(row, 0, QTableWidgetItem(str(r["id"])))
            self.table_receipts.setItem(row, 1, QTableWidgetItem(str(r["date"])))
            self.table_receipts.setItem(row, 2, QTableWidgetItem(str(r.get("time", ""))))
            self.table_receipts.setItem(row, 3, QTableWidgetItem(str(r["store_name"])))
            self.table_receipts.setItem(row, 4, QTableWidgetItem(str(r["category"])))
            
            amount_item = QTableWidgetItem(f"{float(r['total_amount']):.2f} ₴")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table_receipts.setItem(row, 5, amount_item)

        if receipts:
            self.table_receipts.selectRow(0)

    def _render_meta(self, receipt):
        accent_color = "#E86A33"
        subtext = "#A6BFDC" if self.is_dark else "#5A749A"
        meta = (
            f"<b>Магазин:</b> {receipt['store_name']} &nbsp;|&nbsp; "
            f"<b>Дата:</b> {receipt['date']} {receipt.get('time', '')}<br>"
            f"<b>Категорія:</b> {receipt['category']} &nbsp;|&nbsp; "
            f"<b>ФН:</b> {receipt.get('fiscal_number', '—')}<br>"
            f"<b>Сума:</b> <span style='color: {accent_color}; font-size: 15px; font-weight: 800;'>{receipt['total_amount']:.2f} ₴</span>"
        )
        self.lbl_receipt_meta.setStyleSheet(f"font-size: 12px; line-height: 1.4; color: {subtext};")
        self.lbl_receipt_meta.setText(meta)

    def on_receipt_selected(self):
        curr_row = self.table_receipts.currentRow()
        if curr_row < 0:
            return

        receipt_id_item = self.table_receipts.item(curr_row, 0)
        if not receipt_id_item:
            return

        try:
            receipt_id = int(receipt_id_item.text())
        except (ValueError, AttributeError):
            return

        receipt = self.db.get_receipt_by_id(receipt_id)
        if not receipt:
            return

        self._last_selected_receipt = receipt
        self._render_meta(receipt)

        # Update items
        items = receipt.get("items", [])
        self.table_detail_items.clearSpans()
        self.table_detail_items.setRowCount(0)
        for it in items:
            row = self.table_detail_items.rowCount()
            self.table_detail_items.insertRow(row)
            self.table_detail_items.setItem(row, 0, QTableWidgetItem(str(it.get("name", ""))))
            self.table_detail_items.setItem(row, 1, QTableWidgetItem(str(it.get("quantity", 1.0))))
            self.table_detail_items.setItem(row, 2, QTableWidgetItem(f"{float(it.get('unit_price', 0.0)):.2f}"))
            self.table_detail_items.setItem(row, 3, QTableWidgetItem(f"{float(it.get('total_price', 0.0)):.2f}"))

    def on_delete_receipt(self):
        curr_row = self.table_receipts.currentRow()
        if curr_row < 0:
            CustomMessageBox.warning(self, "Видалення", "Оберіть чек зі списку для видалення.")
            return

        receipt_id_item = self.table_receipts.item(curr_row, 0)
        if not receipt_id_item:
            CustomMessageBox.warning(self, "Видалення", "Оберіть чек зі списку для видалення.")
            return

        try:
            receipt_id = int(receipt_id_item.text())
        except (ValueError, AttributeError):
            CustomMessageBox.warning(self, "Видалення", "Оберіть дійсний чек зі списку для видалення.")
            return

        store_item = self.table_receipts.item(curr_row, 3)
        store = store_item.text() if store_item else "Чек"

        res = CustomMessageBox.question(
            self,
            "Підтвердження видалення",
            f"Ви дійсно бажаєте видалити чек №{receipt_id} («{store}»)?",
            yes_text="Видалити",
            no_text="Скасувати",
            is_danger=True
        )
        if res == CustomMessageBox.Yes:
            self.db.delete_receipt(receipt_id)
            self.refresh_table()
            self.table_detail_items.setRowCount(0)
            self._last_selected_receipt = None
            self.lbl_receipt_meta.setText("Чек успішно видалено.")

    def on_export_excel(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Зберегти звіт у Excel", "receipts_report.xlsx",
            "Excel Files (*.xlsx)"
        )
        if file_path:
            cat = self.cb_cat_filter.currentText()
            search = self.edit_search.text().strip()
            success = self.report_gen.export_to_excel(file_path, category=cat, search=search)
            if success:
                CustomMessageBox.information(self, "Успіх", f"Звіт успішно збережено в файл:\n{file_path}")
            else:
                CustomMessageBox.warning(self, "Увага", "Немає записів для експорту.")

    def on_export_csv(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Зберегти звіт у CSV", "receipts_report.csv",
            "CSV Files (*.csv)"
        )
        if file_path:
            cat = self.cb_cat_filter.currentText()
            search = self.edit_search.text().strip()
            success = self.report_gen.export_to_csv(file_path, category=cat, search=search)
            if success:
                CustomMessageBox.information(self, "Успіх", f"CSV звіт успішно збережено в:\n{file_path}")
            else:
                CustomMessageBox.warning(self, "Увага", "Немає записів для експорту.")
