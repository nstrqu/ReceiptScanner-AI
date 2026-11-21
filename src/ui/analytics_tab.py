# -*- coding: utf-8 -*-
"""
Interactive Financial Analytics & Charts Tab.
Provides expense breakdowns, KPI cards, category donut charts, and timeline trends.
"""
from datetime import datetime, timedelta
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QComboBox, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QSplitter
)

from src.ui.icons import get_icon

import matplotlib
matplotlib.use('QtAgg')
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class AnalyticsTab(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.is_dark = True
        self._kpi_cards = []
        self._themed_labels = []
        self.init_ui()

    def set_theme(self, is_dark: bool):
        """Update chart backgrounds and colors to match active theme."""
        self.is_dark = is_dark
        bg_color = '#1D0E26' if is_dark else '#FFF8FC'
        self.fig_pie.set_facecolor(bg_color)
        self.fig_bar.set_facecolor(bg_color)

        title_color = "#FFA8D5" if is_dark else "#FF4D8D"
        for lbl in self._themed_labels:
            lbl.setStyleSheet(f"font-weight: 800; font-size: 13.5px; color: {title_color};")

        self.btn_refresh.setIcon(get_icon("refresh", title_color, 15))

        # Update KPI card colors
        for card, title_lbl, val_lbl, color_dark, color_light in self._kpi_cards:
            t_color = "#C5B2D8" if is_dark else "#8F6E8C"
            title_lbl.setStyleSheet(f"font-size: 11px; font-weight: 800; color: {t_color}; letter-spacing: 0.5px; text-transform: uppercase;")
            val_color = color_dark if is_dark else color_light
            val_lbl.setStyleSheet(f"font-size: 20px; font-weight: 800; color: {val_color};")

        self.refresh_data()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 14)
        layout.setSpacing(12)

        # Header & Filter Bar
        filter_bar = QHBoxLayout()
        filter_bar.setSpacing(10)

        title = QLabel("Фінансова аналітика витрат")
        title.setObjectName("TitleLabel")
        filter_bar.addWidget(title)
        filter_bar.addStretch()

        filter_bar.addWidget(QLabel("Період:"))
        self.cb_period = QComboBox()
        self.cb_period.addItems(["Всі записи", "Останні 30 днів", "Останні 7 днів", "Цей рік"])
        self.cb_period.currentIndexChanged.connect(self.on_period_changed)
        filter_bar.addWidget(self.cb_period)

        self.btn_refresh = QPushButton("Оновити дані")
        self.btn_refresh.setIcon(get_icon("refresh", "#FF2A85", 15))
        self.btn_refresh.clicked.connect(self.refresh_data)
        filter_bar.addWidget(self.btn_refresh)

        layout.addLayout(filter_bar)

        # KPI Summary Cards
        kpi_layout = QHBoxLayout()
        kpi_layout.setSpacing(10)

        self.card_total = self._create_kpi_card("Загальні витрати", "0.00 грн", "#E86A33", "#E86A33")
        self.card_count = self._create_kpi_card("Кількість чеків", "0", "#F6AE2D", "#F59E0B")
        self.card_avg = self._create_kpi_card("Середній чек", "0.00 грн", "#3A86FF", "#2563EB")
        self.card_top_cat = self._create_kpi_card("Основна категорія", "Немає", "#E64980", "#DB2777")

        kpi_layout.addWidget(self.card_total)
        kpi_layout.addWidget(self.card_count)
        kpi_layout.addWidget(self.card_avg)
        kpi_layout.addWidget(self.card_top_cat)
        layout.addLayout(kpi_layout)

        # Charts Area (Splitter for Donut & Bar Chart)
        charts_splitter = QSplitter(Qt.Horizontal)
        charts_splitter.setHandleWidth(8)

        # Chart 1: Donut Category Breakdown
        frame_chart1 = QFrame()
        frame_chart1.setObjectName("CardFrame")
        layout_c1 = QVBoxLayout(frame_chart1)
        layout_c1.setContentsMargins(12, 10, 12, 10)
        layout_c1.setSpacing(6)
        lbl_c1 = QLabel("Розподіл витрат за категоріями")
        lbl_c1.setStyleSheet("font-weight: 700; font-size: 13px; color: #F6AE2D;")
        self._themed_labels.append(lbl_c1)
        layout_c1.addWidget(lbl_c1)

        self.fig_pie = Figure(figsize=(5, 3.8), facecolor='#131E35')
        self.canvas_pie = FigureCanvas(self.fig_pie)
        layout_c1.addWidget(self.canvas_pie)
        charts_splitter.addWidget(frame_chart1)

        # Chart 2: Daily Expenses Timeline
        frame_chart2 = QFrame()
        frame_chart2.setObjectName("CardFrame")
        layout_c2 = QVBoxLayout(frame_chart2)
        layout_c2.setContentsMargins(12, 10, 12, 10)
        layout_c2.setSpacing(6)
        lbl_c2 = QLabel("Динаміка витрат по днях")
        lbl_c2.setStyleSheet("font-weight: 700; font-size: 13px; color: #F6AE2D;")
        self._themed_labels.append(lbl_c2)
        layout_c2.addWidget(lbl_c2)

        self.fig_bar = Figure(figsize=(5, 3.8), facecolor='#131E35')
        self.canvas_bar = FigureCanvas(self.fig_bar)
        layout_c2.addWidget(self.canvas_bar)
        charts_splitter.addWidget(frame_chart2)

        layout.addWidget(charts_splitter, 1)

        # Bottom: Top Items Table
        bottom_frame = QFrame()
        bottom_frame.setObjectName("CardFrame")
        bottom_layout = QVBoxLayout(bottom_frame)
        bottom_layout.setContentsMargins(12, 10, 12, 10)
        bottom_layout.setSpacing(8)

        lbl_top = QLabel("Топ-5 статей витрат за товарами")
        lbl_top.setStyleSheet("font-weight: 700; font-size: 13px; color: #F6AE2D;")
        self._themed_labels.append(lbl_top)
        bottom_layout.addWidget(lbl_top)

        self.table_top = QTableWidget(0, 4)
        self.table_top.setHorizontalHeaderLabels(["Назва товару", "Всього витрачено (грн)", "Кількість", "Частота покупок"])
        self.table_top.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table_top.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table_top.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table_top.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table_top.setMaximumHeight(135)
        bottom_layout.addWidget(self.table_top)

        layout.addWidget(bottom_frame)

        self.refresh_data()

    def _create_kpi_card(self, title: str, val: str, color_dark: str, color_light: str) -> QFrame:
        card = QFrame()
        card.setObjectName("KPICard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(4)

        lbl_t = QLabel(title)
        lbl_t.setStyleSheet("font-size: 11px; font-weight: 700; color: #94A3B8; letter-spacing: 0.5px; text-transform: uppercase;")
        
        lbl_v = QLabel(val)
        lbl_v.setStyleSheet(f"font-size: 20px; font-weight: 800; color: {color_dark};")
        lbl_v.setObjectName("ValLabel")

        layout.addWidget(lbl_t)
        layout.addWidget(lbl_v)

        self._kpi_cards.append((card, lbl_t, lbl_v, color_dark, color_light))
        return card

    def on_period_changed(self):
        self.refresh_data()

    def refresh_data(self):
        # Calculate date range
        period = self.cb_period.currentText()
        start_date, end_date = "", ""
        now = datetime.now()

        if period == "Останні 30 днів":
            start_date = (now - timedelta(days=30)).strftime("%Y-%m-%d")
        elif period == "Останні 7 днів":
            start_date = (now - timedelta(days=7)).strftime("%Y-%m-%d")
        elif period == "Цей рік":
            start_date = f"{now.year}-01-01"

        # Update KPIs
        stats = self.db.get_summary_stats(start_date, end_date)
        self.card_total.findChild(QLabel, "ValLabel").setText(f"{stats['total_spent']:,.2f} грн")
        self.card_count.findChild(QLabel, "ValLabel").setText(str(stats['total_receipts']))
        self.card_avg.findChild(QLabel, "ValLabel").setText(f"{stats['avg_receipt']:,.2f} грн")
        self.card_top_cat.findChild(QLabel, "ValLabel").setText(stats['top_category'])

        # Draw Charts
        self._plot_pie_chart(start_date, end_date)
        self._plot_bar_chart(start_date, end_date)

        # Update Top Items
        top_items = self.db.get_top_items(limit=5)
        self.table_top.setRowCount(0)
        if not top_items:
            self.table_top.setRowCount(1)
            empty_item = QTableWidgetItem("Дані про покупки відсутні. Збережіть чеки з товарами для формування рейтингу.")
            empty_item.setTextAlignment(Qt.AlignCenter)
            empty_item.setFlags(Qt.NoItemFlags)
            self.table_top.setItem(0, 0, empty_item)
            self.table_top.setSpan(0, 0, 1, 4)
        else:
            self.table_top.clearSpans()
            for idx, it in enumerate(top_items):
                row = self.table_top.rowCount()
                self.table_top.insertRow(row)
                self.table_top.setItem(row, 0, QTableWidgetItem(f"#{idx+1}  {str(it['name'])}"))
                self.table_top.setItem(row, 1, QTableWidgetItem(f"{float(it['total_spent']):.2f}"))
                self.table_top.setItem(row, 2, QTableWidgetItem(str(it['total_qty'])))
                self.table_top.setItem(row, 3, QTableWidgetItem(f"{it['frequency']} разів"))

    def _plot_pie_chart(self, start_date: str, end_date: str):
        self.fig_pie.clear()
        cats = self.db.get_category_breakdown(start_date, end_date)

        bg_color = '#131E35' if self.is_dark else '#F8FAFD'
        text_color = '#FAF5EC' if self.is_dark else '#1A283E'
        subtext_color = '#A6BFDC' if self.is_dark else '#5A749A'
        edge_color = '#131E35' if self.is_dark else '#F8FAFD'

        ax = self.fig_pie.add_subplot(111)
        ax.set_facecolor(bg_color)
        self.fig_pie.set_facecolor(bg_color)

        if not cats:
            ax.text(0.5, 0.5, "Немає збережених чеків\nдля побудови діаграми",
                    horizontalalignment='center', verticalalignment='center',
                    color=subtext_color, fontsize=11)
            self.canvas_pie.draw()
            return

        labels = [c['category'] for c in cats]
        values = [c['total'] for c in cats]
        colors = (
            ['#E86A33', '#3A86FF', '#F6AE2D', '#E64980', '#2EC4B6', '#FF9F1C', '#4895EF', '#FF70A6']
            if self.is_dark
            else ['#E86A33', '#2563EB', '#F59E0B', '#DB2777', '#0D9488', '#F97316', '#3B82F6', '#EC4899']
        )

        wedges, texts, autotexts = ax.pie(
            values,
            labels=labels,
            autopct=lambda pct: f'{pct:.1f}%' if pct >= 4.0 else '',
            pctdistance=0.78,
            labeldistance=1.16,
            startangle=140,
            colors=colors[:len(labels)],
            wedgeprops=dict(width=0.38, edgecolor=edge_color, linewidth=2.8),
            textprops=dict(color=text_color, fontsize=9.5, weight='600')
        )
        for at in autotexts:
            at.set_color('#FFFFFF')
            at.set_fontsize(9)
            at.set_weight('bold')

        # Center: display total expenditure
        total_val = sum(values)
        ax.text(0, 0.05, "Всього", ha='center', va='center', color=subtext_color, fontsize=9, fontweight='bold')
        ax.text(0, -0.08, f"{total_val:,.0f} ₴", ha='center', va='center', color=text_color, fontsize=11.5, fontweight='bold')

        self.fig_pie.tight_layout()
        self.canvas_pie.draw()

    def _plot_bar_chart(self, start_date: str, end_date: str):
        self.fig_bar.clear()
        daily = self.db.get_daily_expenses(start_date, end_date)

        bg_color = '#131E35' if self.is_dark else '#F8FAFD'
        text_color = '#FAF5EC' if self.is_dark else '#1A283E'
        subtext_color = '#A6BFDC' if self.is_dark else '#5A749A'
        grid_color = '#1E2D4A' if self.is_dark else '#D2DCED'
        spine_color = '#2B426B' if self.is_dark else '#CAD7EC'

        ax = self.fig_bar.add_subplot(111)
        ax.set_facecolor(bg_color)
        self.fig_bar.set_facecolor(bg_color)

        if not daily:
            ax.text(0.5, 0.5, "Немає даних за обраний період",
                    horizontalalignment='center', verticalalignment='center',
                    color=subtext_color, fontsize=11)
            self.canvas_bar.draw()
            return

        dates = [d['date'][-5:] for d in daily]  # MM-DD
        amounts = [float(d['total']) for d in daily]

        import numpy as np
        x_indices = np.arange(len(dates))

        crest_color = '#F6AE2D' if self.is_dark else '#E86A33'
        crest_glow = '#FFE29C' if self.is_dark else '#FFA880'
        badge_bg = '#1E2D4A' if self.is_dark else '#FFFFFF'
        badge_edge = '#F6AE2D' if self.is_dark else '#E86A33'

        if len(dates) >= 3:
            try:
                from scipy.interpolate import make_interp_spline
                x_dense = np.linspace(0, len(dates) - 1, 200)
                spline = make_interp_spline(x_indices, amounts, k=2)
                y_dense = spline(x_dense)
                y_dense = np.clip(y_dense, 0, None)
            except Exception:
                x_dense = x_indices
                y_dense = np.array(amounts)
        else:
            x_dense = x_indices
            y_dense = np.array(amounts)

        # 1. 70s Retro Pop Wave Layers (Blue, Yellow, Orange & Coral Pink)
        if self.is_dark:
            ax.fill_between(x_dense, 0, y_dense, color='#3A86FF', alpha=0.25, zorder=2)
            ax.fill_between(x_dense, 0, y_dense * 0.72, color='#E86A33', alpha=0.28, zorder=2)
            ax.fill_between(x_dense, 0, y_dense * 0.45, color='#F6AE2D', alpha=0.32, zorder=2)
            ax.fill_between(x_dense, 0, y_dense * 0.22, color='#E64980', alpha=0.30, zorder=2)
        else:
            ax.fill_between(x_dense, 0, y_dense, color='#3A86FF', alpha=0.18, zorder=2)
            ax.fill_between(x_dense, 0, y_dense * 0.72, color='#E86A33', alpha=0.22, zorder=2)
            ax.fill_between(x_dense, 0, y_dense * 0.45, color='#F6AE2D', alpha=0.26, zorder=2)
            ax.fill_between(x_dense, 0, y_dense * 0.22, color='#E64980', alpha=0.24, zorder=2)

        # 2. Glowing Crest Ribbon Line (Warm Honey & Terracotta contour)
        ax.plot(x_dense, y_dense, color=crest_color, linewidth=5.5, alpha=0.30, zorder=3)
        ax.plot(x_dense, y_dense, color=crest_glow, linewidth=3.0, alpha=0.80, zorder=4)
        ax.plot(x_dense, y_dense, color='#FFFFFF', linewidth=1.5, alpha=0.95, zorder=5)

        # 3. Data points as Daisy pearls
        ax.scatter(x_indices, amounts, s=80, facecolor='#FFFFFF', edgecolor=crest_color, linewidth=2.6, zorder=6)

        # 4. Badges above points
        max_y = max(amounts) if amounts else 1.0
        ax.set_ylim(0, max_y * 1.25)
        if len(dates) > 1:
            ax.set_xlim(-0.25, len(dates) - 0.75)

        for x, y in zip(x_indices, amounts):
            ax.annotate(f"{int(y)} ₴", xy=(x, y), xytext=(0, 9), textcoords="offset points",
                        ha='center', va='bottom', color=text_color, fontsize=9.2, fontweight='bold',
                        bbox=dict(boxstyle="round,pad=0.28", facecolor=badge_bg, edgecolor=badge_edge, alpha=0.92, lw=1.2))

        # Grid & Spines
        ax.set_xticks(x_indices)
        ax.set_xticklabels(dates, color=text_color, fontsize=9.5, fontweight='600')
        ax.tick_params(axis='y', colors=subtext_color, labelsize=9)
        ax.grid(axis='y', color=grid_color, linestyle='--', alpha=0.7, zorder=1)

        for spine in ax.spines.values():
            spine.set_color(spine_color)
            spine.set_linewidth(1.2)

        self.fig_bar.tight_layout()
        self.canvas_bar.draw()
