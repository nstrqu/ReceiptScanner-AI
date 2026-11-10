# -*- coding: utf-8 -*-
"""
Report Generation & Data Export Module (Excel & CSV).
"""
import csv
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

class ReportGenerator:
    def __init__(self, db_manager):
        self.db = db_manager

    def export_to_csv(self, file_path: str, category: str = "", search: str = "") -> bool:
        """Export receipts to CSV with UTF-8 BOM for Excel compatibility."""
        receipts = self.db.get_all_receipts(search=search, category=category)
        if not receipts:
            return False

        with open(file_path, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(["ID", "Дата", "Час", "Магазин", "Категорія", "Сума (грн)", "Фіскальний номер"])
            for r in receipts:
                writer.writerow([
                    r["id"],
                    r["date"],
                    r.get("time", ""),
                    r["store_name"],
                    r["category"],
                    f"{r['total_amount']:.2f}",
                    r.get("fiscal_number", "")
                ])
        return True

    def export_to_excel(self, file_path: str, category: str = "", search: str = "") -> bool:
        """Export receipts and detailed items to a styled Excel (.xlsx) file."""
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
            from openpyxl.utils import get_column_letter

            wb = openpyxl.Workbook()
            
            # --- Sheet 1: Receipts Summary ---
            ws_summary = wb.active
            ws_summary.title = "Зведення чеків"

            # Title
            ws_summary["A1"] = "ФІНАНСОВИЙ ЗВІТ ПО ЧЕКАХ"
            ws_summary["A1"].font = Font(name="Segoe UI", size=16, bold=True, color="1E1E2E")
            ws_summary["A2"] = f"Сформовано: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
            ws_summary["A2"].font = Font(name="Segoe UI", size=10, italic=True, color="6C7086")

            headers = ["ID", "Дата", "Час", "Магазин / Торгова точка", "Категорія", "Сума (грн)", "Фіскальний №"]
            header_fill = PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid")
            header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
            border_thin = Border(
                left=Side(style='thin', color='D9D9D9'),
                right=Side(style='thin', color='D9D9D9'),
                top=Side(style='thin', color='D9D9D9'),
                bottom=Side(style='thin', color='D9D9D9')
            )

            for col_idx, h in enumerate(headers, start=1):
                cell = ws_summary.cell(row=4, column=col_idx, value=h)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center")

            receipts = self.db.get_all_receipts(search=search, category=category)
            row_idx = 5
            total_sum = 0.0

            for r in receipts:
                ws_summary.cell(row=row_idx, column=1, value=r["id"]).alignment = Alignment(horizontal="center")
                ws_summary.cell(row=row_idx, column=2, value=r["date"]).alignment = Alignment(horizontal="center")
                ws_summary.cell(row=row_idx, column=3, value=r.get("time", "")).alignment = Alignment(horizontal="center")
                ws_summary.cell(row=row_idx, column=4, value=r["store_name"])
                ws_summary.cell(row=row_idx, column=5, value=r["category"])
                
                amount_cell = ws_summary.cell(row=row_idx, column=6, value=float(r["total_amount"]))
                amount_cell.number_format = '#,##0.00'
                amount_cell.alignment = Alignment(horizontal="right")
                
                ws_summary.cell(row=row_idx, column=7, value=r.get("fiscal_number", ""))
                
                for c in range(1, 8):
                    ws_summary.cell(row=row_idx, column=c).border = border_thin
                    
                total_sum += float(r["total_amount"])
                row_idx += 1

            # Total Row
            ws_summary.cell(row=row_idx, column=5, value="ВСЬОГО:").font = Font(name="Segoe UI", bold=True)
            total_cell = ws_summary.cell(row=row_idx, column=6, value=total_sum)
            total_cell.font = Font(name="Segoe UI", bold=True, color="1E1E2E")
            total_cell.number_format = '#,##0.00'
            total_cell.fill = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")

            # --- Sheet 2: Items Details ---
            ws_items = wb.create_sheet(title="Деталізація товарів")
            ws_items["A1"] = "ДЕТАЛЬНИЙ ПЕРЕЛІК ТОВАРІВ З ЧЕКІВ"
            ws_items["A1"].font = Font(name="Segoe UI", size=14, bold=True, color="1E1E2E")

            item_headers = ["Чек ID", "Магазин", "Дата", "Назва товару", "Кількість", "Ціна за од. (грн)", "Сума (грн)", "Категорія"]
            for col_idx, h in enumerate(item_headers, start=1):
                cell = ws_items.cell(row=3, column=col_idx, value=h)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center")

            item_row_idx = 4
            for r in receipts:
                full = self.db.get_receipt_by_id(r["id"])
                if not full:
                    continue
                for it in full.get("items", []):
                    ws_items.cell(row=item_row_idx, column=1, value=r["id"]).alignment = Alignment(horizontal="center")
                    ws_items.cell(row=item_row_idx, column=2, value=r["store_name"])
                    ws_items.cell(row=item_row_idx, column=3, value=r["date"]).alignment = Alignment(horizontal="center")
                    ws_items.cell(row=item_row_idx, column=4, value=it.get("name", ""))
                    ws_items.cell(row=item_row_idx, column=5, value=it.get("quantity", 1.0)).alignment = Alignment(horizontal="right")
                    
                    up_cell = ws_items.cell(row=item_row_idx, column=6, value=it.get("unit_price", 0.0))
                    up_cell.number_format = '#,##0.00'
                    
                    tp_cell = ws_items.cell(row=item_row_idx, column=7, value=it.get("total_price", 0.0))
                    tp_cell.number_format = '#,##0.00'
                    
                    ws_items.cell(row=item_row_idx, column=8, value=it.get("category", ""))
                    for c in range(1, 9):
                        ws_items.cell(row=item_row_idx, column=c).border = border_thin
                    item_row_idx += 1

            # Auto-adjust column widths
            for sheet in [ws_summary, ws_items]:
                for col in sheet.columns:
                    max_len = max(len(str(cell.value or '')) for cell in col)
                    col_letter = get_column_letter(col[0].column)
                    sheet.column_dimensions[col_letter].width = max(max_len + 4, 12)

            wb.save(file_path)
            return True
        except Exception as e:
            print(f"[ReportGenerator] Excel export error: {e}")
            return self.export_to_csv(file_path.replace(".xlsx", ".csv"), category, search)
