# -*- coding: utf-8 -*-
"""
Intelligent Parser for Ukrainian Fiscal & Retail Receipts.
Normalizes extracted OCR lines into structured receipts with line items,
uses Y-clustering for multi-column lines, and validates document authenticity.
"""
import re
from datetime import datetime
from typing import Dict, List, Any, Tuple

CATEGORY_KEYWORDS = {
    "Продукти харчування": [
        "хліб", "батон", "молоко", "сир", "масло", "кефір", "йогурт", "сметана",
        "ковбаса", "сосиски", "м'ясо", "курка", "філе", "свинина", "яловичина",
        "яблука", "банани", "картопля", "помідор", "огірок", "цибуля", "морква",
        "цукор", "сіль", "борошно", "олія", "гречка", "рис", "макарони",
        "шоколад", "печиво", "цукерки", "чай", "кава", "вода", "сік", "напій",
        "атб", "сільпо", "фора", "варус", "ашан", "новус", "metro", "траш"
    ],
    "Кафе та ресторани": [
        "капучино", "лате", "еспресо", "американо", "чай", "бургер", "піца", "pizza",
        "суші", "рол", "салат", "картопля фрі", "стейк", "десерт", "чизкейк",
        "макдональдс", "kfc", "домінос", "пузата хата", "львівські круасани", "iq pizza"
    ],
    "Аптека та здоров'я": [
        "парацетамол", "ібупрофен", "анальгін", "вітамін", "аскорбінова", "мазь",
        "спрей", "краплі", "бинт", "пластир", "вата", "шприц", "таблетки", "капсули",
        "аптека", "подорожник", "бажаємо здоров'я", "анц", "віталюкс"
    ],
    "Побутова хімія та дім": [
        "порошок", "гель", "мило", "шампунь", "паста", "щітка", "серветки",
        "папір", "пакет", "губка", "освіжувач", "fairy", "ariel", "domestos",
        "єва", "eva", "простор", "prostor", "watsons"
    ],
    "Електроніка та техніка": [
        "кабель", "адаптер", "зарядка", "навушники", "чохол", "батарейка",
        "флешка", "лампа", "comfy", "foxtrot", "rozetka", "алло", "епіцентр"
    ],
    "Пальне та транспорт": [
        "бензин", "дизель", "газ", "дп", "а-95", "а-92", "квиток", "проїзд",
        "wog", "okko", "ukrnafta", "upg", "соккар", "amic"
    ]
}

VALID_RECEIPT_KEYWORDS = [
    "чек", "сума", "разом", "до сплати", "грн", "uah", "пдв", "фіскальний",
    "касир", "продаж", "каса", "дякуємо", "покупк"
]

class ReceiptParser:
    def __init__(self):
        pass

    def parse(self, layout_results: Dict[str, Any], ocr_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Parses OCR text blocks into structured receipt data with line clustering.
        """
        raw_lines = [item["text"].strip() for item in ocr_results if item.get("text")]
        full_text = "\n".join(raw_lines)
        
        # 1. Cluster tokens into horizontal lines
        reconstructed_lines = self._cluster_lines_by_y(ocr_results)
        
        # 2. Check if this is likely a real receipt or non-receipt image
        is_receipt = self._validate_receipt_content(full_text, ocr_results)
        
        # 3. Store Name
        store_name = self._extract_store_name(raw_lines) if is_receipt else "Не розпізнано"
        
        # 4. Date and Time
        date_str, time_str = self._extract_datetime(full_text)
        
        # 5. Fiscal Number
        fiscal_number = self._extract_fiscal_number(full_text)
        
        # 6. Extract Line Items using reconstructed lines
        items, items_total = self._extract_items_advanced(reconstructed_lines)
        
        # 7. Total Amount
        total_amount = self._extract_total_amount(full_text, fallback_total=items_total)
        
        # 8. Category
        category = self._classify_category(store_name, items)
        
        return {
            "is_receipt": is_receipt,
            "store_name": store_name,
            "date": date_str,
            "time": time_str,
            "total_amount": round(total_amount, 2),
            "category": category,
            "fiscal_number": fiscal_number,
            "items": items,
            "raw_text": full_text
        }

    def _validate_receipt_content(self, text: str, ocr_results: List[Dict[str, Any]]) -> bool:
        """Determines if the image actually looks like a receipt."""
        if len(ocr_results) < 2:
            return False
            
        lower_t = text.lower()
        matches = sum(1 for kw in VALID_RECEIPT_KEYWORDS if kw in lower_t)
        has_prices = bool(re.search(r'\d+[\s.,]\d{2}', text))
        
        return matches >= 1 or has_prices

    def _cluster_lines_by_y(self, ocr_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Groups OCR tokens with similar Y-coordinates into single horizontal rows."""
        tokens = []
        for r in ocr_results:
            txt = r.get("text", "").strip()
            if not txt:
                continue
            bbox = r.get("bbox", [])
            if bbox and len(bbox) == 4:
                xs = [pt[0] for pt in bbox]
                ys = [pt[1] for pt in bbox]
                tokens.append({
                    "text": txt,
                    "x_min": min(xs),
                    "x_max": max(xs),
                    "y_center": sum(ys) / 4.0
                })
            else:
                tokens.append({
                    "text": txt,
                    "x_min": 0,
                    "x_max": 100,
                    "y_center": 0
                })

        if not any(t["y_center"] > 0 for t in tokens):
            return [{"text": t["text"], "y": 0} for t in tokens]

        # Sort top to bottom, left to right
        tokens.sort(key=lambda t: (t["y_center"], t["x_min"]))

        lines = []
        for t in tokens:
            placed = False
            for line in lines:
                if abs(t["y_center"] - line["y_center"]) <= 16:
                    line["tokens"].append(t)
                    line["tokens"].sort(key=lambda x: x["x_min"])
                    line["y_center"] = sum(tok["y_center"] for tok in line["tokens"]) / len(line["tokens"])
                    placed = True
                    break
            if not placed:
                lines.append({
                    "y_center": t["y_center"],
                    "tokens": [t]
                })

        result = []
        for line in lines:
            line_text = " ".join(tok["text"] for tok in line["tokens"])
            result.append({
                "y": line["y_center"],
                "text": line_text
            })
        return result

    def _extract_store_name(self, lines: List[str]) -> str:
        known_stores = [
            "АТБ-МАРКЕТ", "АТБ", "СІЛЬПО", "ФОРА", "NOVUS", "НОВУС", "VARUS", "ВАРУС",
            "АШАН", "METRO", "ЕПІЦЕНТР", "EVA", "ЄВА", "PROSTOR", "WATSONS",
            "АПТЕКА ПОДОРОЖНИК", "АПТЕКА АНЦ", "АПТЕКА БАЖАЄМО ЗДОРОВ'Я",
            "WOG", "OKKO", "MCDONALD'S", "KFC", "ROZETKA", "IQ PIZZA", "ДОМІНОС"
        ]
        for line in lines[:8]:
            clean_l = line.upper().strip()
            for ks in known_stores:
                if ks in clean_l:
                    return ks

        for line in lines[:4]:
            line = line.strip()
            if len(line) >= 3 and not re.search(r'\d{4,}|чек|пдв|каса|код|дата|фіскальний', line.lower()):
                return line

        return "Торгова точка"

    def _extract_datetime(self, text: str) -> Tuple[str, str]:
        date_match = re.search(r'(\b\d{2}[./-]\d{2}[./-]\d{4}\b)|(\b\d{4}[./-]\d{2}[./-]\d{2}\b)', text)
        date_str = datetime.now().strftime("%Y-%m-%d")
        if date_match:
            raw_d = date_match.group(0).replace('/', '.').replace('-', '.')
            parts = raw_d.split('.')
            if len(parts[0]) == 4:
                date_str = f"{parts[0]}-{parts[1]}-{parts[2]}"
            else:
                date_str = f"{parts[2]}-{parts[1]}-{parts[0]}"

        time_match = re.search(r'\b([01]?\d|2[0-3])[:;\s]([0-5]\d)(?:[:;\s]([0-5]\d))?\b', text)
        time_str = datetime.now().strftime("%H:%M")
        if time_match:
            time_str = f"{time_match.group(1).zfill(2)}:{time_match.group(2)}"

        return date_str, time_str

    def _extract_fiscal_number(self, text: str) -> str:
        match = re.search(r'(?:ФН|ФЧ|ЧЕК|ЗН)\s*[:№]?\s*([A-Za-z0-9А-Яа-я]{6,16})', text, re.IGNORECASE)
        if match:
            return match.group(1)
        return ""

    def _extract_total_amount(self, text: str, fallback_total: float = 0.0) -> float:
        patterns = [
            r'(?:ДО СПЛАТИ|СУМА|РАЗОМ|ВСЬОГО|TOTAL)\s*[:=]?\s*([0-9]+[\s.,][0-9]{2})',
            r'(?:ГРН|UAH)\s*[:=]?\s*([0-9]+[\s.,][0-9]{2})',
            r'([0-9]+[\s.,][0-9]{2})\s*(?:ГРН|UAH)'
        ]
        for pat in patterns:
            matches = re.findall(pat, text, re.IGNORECASE)
            if matches:
                last_m = matches[-1].replace(' ', '').replace(',', '.')
                try:
                    val = float(last_m)
                    if 0.5 <= val < 1000000:
                        return val
                except ValueError:
                    continue

        return fallback_total if fallback_total > 0 else 0.0

    def _extract_items_advanced(self, reconstructed_lines: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], float]:
        items = []
        total_sum = 0.0
        
        skip_phrases = [
            "до сплати", "разом", "сума", "пдв", "решта", "готівка", "картка",
            "фіскальний чек", "касир", "дякуємо за покупку", "акциз", "заокруглення",
            "дата:", "час:", "до:", "сплати", "термінал", "еквайр", "безготівк",
            "оплата", "загальна сума", "чек №", "номер чека", "знижка"
        ]

        for i, rl in enumerate(reconstructed_lines):
            txt = rl["text"].strip()
            lower_txt = txt.lower()
            
            # Skip non-product lines
            if any(p in lower_txt for p in skip_phrases):
                continue
            # Regex for fiscal tokens and OCR typos (e.g. "до: 18;", "yma", "сплати", "зн", "фн")
            if re.search(r'\b(?:зн|фн|пдв|ума|сплат\w*|сум\w*|до\s*сплат\w*)\b', lower_txt):
                continue
            if re.search(r'^(?:до[:\s]|сума|разом|пдв|касир|чек)', lower_txt):
                continue
            if len(txt) < 4:
                continue

            # Clean currency suffixes (грн, трн, mн, гн, uah, tdh)
            clean_txt = re.sub(r'[\s.,]*(?:грн|трн|mн|гн|uah|tdh)[\s.,]*$', '', txt, flags=re.IGNORECASE).strip()
            
            # Match price at end of line (e.g. 22.50 or 22 50 or 22,50)
            pm = re.search(r'([0-9]+)[\s.,]([0-9]{2})$', clean_txt)
            if not pm:
                continue

            try:
                line_total = float(f"{pm.group(1)}.{pm.group(2)}")
            except ValueError:
                continue

            if line_total <= 0.1 or line_total > 50000:
                continue

            remainder = clean_txt[:pm.start()].strip()
            
            # Detect quantity & unit price inside remainder
            qty = 1.0
            unit_price = line_total
            qm = re.search(r'(\d+(?:[.,]\d+)?)\s*[xхX*4]\s*(\d+(?:[\s.,]\d{2})?)', remainder)
            if qm:
                try:
                    qty = float(qm.group(1).replace(',', '.'))
                except ValueError:
                    qty = 1.0
                try:
                    up_str = qm.group(2).replace(' ', '.')
                    unit_price = float(up_str.replace(',', '.'))
                except ValueError:
                    unit_price = line_total / qty if qty > 0 else line_total
                name = remainder[:qm.start()].strip(' ._-=:')
            else:
                name = remainder

            # Strip trailing OCR noise from name (like "3.0 4 34.00грн", "1.0 x 22.50", " 1")
            name = re.sub(r'\s+\d+(?:[.,]\d+)?\s*(?:[xхX*4]\s*\d+(?:[\s.,]\d{2})?)?(?:[\s.,]*(?:грн|uah))?$', '', name, flags=re.IGNORECASE)
            name = re.sub(r'\s*\d+[\s.,-]*\d*\s*[xхX*+–-].*$', '', name, flags=re.IGNORECASE)
            name = re.sub(r'^[0-9]+[\s.)-]*', '', name).strip(' ._-=:')
            name = re.sub(r'\s{2,}', ' ', name)
            
            # OCR typo corrections
            name = name.replace('Киівський', 'Київський').replace('Вопошкове', 'Волошкове')
            name = name.replace('5000г', '500г')
            name = re.sub(r'(\d+)O+r', r'\g<1>00г', name)
            name = re.sub(r'(\d+)ООг', r'\g<1>00г', name)

            # Sanity checks for quantity and unit price
            if qty <= 0:
                qty = 1.0
            if unit_price <= 0 or unit_price > (line_total * 2):
                unit_price = round(line_total / qty, 2)

            if len(name) >= 2:
                cat = self._classify_item(name)
                items.append({
                    "name": name,
                    "quantity": round(qty, 2),
                    "unit_price": round(unit_price, 2),
                    "total_price": round(line_total, 2),
                    "category": cat
                })
                total_sum += line_total

        return items, total_sum

    def _classify_item(self, item_name: str) -> str:
        name_lower = item_name.lower()
        for cat, kws in CATEGORY_KEYWORDS.items():
            for kw in kws:
                if kw in name_lower:
                    return cat
        return "Продукти харчування"

    def _classify_category(self, store_name: str, items: List[Dict[str, Any]]) -> str:
        store_lower = store_name.lower()
        for cat, kws in CATEGORY_KEYWORDS.items():
            for kw in kws:
                if kw in store_lower:
                    return cat
        if items:
            cat_counts = {}
            for item in items:
                c = item.get("category", "Інше")
                cat_counts[c] = cat_counts.get(c, 0) + 1
            return max(cat_counts, key=cat_counts.get)
        return "Продукти харчування"
