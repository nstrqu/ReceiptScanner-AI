import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from src.core.image_utils import imwrite_unicode

def generate_sample_receipts():
    samples_dir = Path(__file__).resolve().parent
    samples_dir.mkdir(parents=True, exist_ok=True)
    
    receipts_spec = [
        {
            "filename": "sample_atb.jpg",
            "store": "АТБ-МАРКЕТ",
            "address": "м. Київ, вул. Хрещатик, 24",
            "date": "24.10.2026",
            "time": "14:35",
            "cashier": "Касир: Шевченко О.В.",
            "fn": "ФН 3000847291",
            "zn": "ЗН АБ89210944",
            "items": [
                ("Хліб Київський нарізний 500г", 1.0, 22.50, 22.50),
                ("Молоко Яготинське 2.6% 900г", 2.0, 42.00, 84.00),
                ("Сир Комо Тенеро 50% 180г", 1.0, 89.90, 89.90),
                ("Масло Волошкове поле 73% 200г", 1.0, 78.50, 78.50),
                ("Шоколад Roshen молочний 85г", 3.0, 34.00, 102.00)
            ],
            "total": 376.90
        },
        {
            "filename": "sample_pharmacy.jpg",
            "store": "АПТЕКА ПОДОРОЖНИК",
            "address": "м. Львів, пл. Ринок, 12",
            "date": "23.10.2026",
            "time": "11:20",
            "cashier": "Провізор: Ковальчук М.І.",
            "fn": "ФН 4001928374",
            "zn": "ЗН ПД55410912",
            "items": [
                ("Парацетамол-Дарниця 500мг №10", 2.0, 28.50, 57.00),
                ("Вітамін С 500мг таблетки №30", 1.0, 145.00, 145.00),
                ("Бинт стерильний 7м х 14см", 2.0, 19.50, 39.00),
                ("Пластир бактерицидний набір №10", 1.0, 42.00, 42.00),
                ("Спрей назальний Евказолін 15мл", 1.0, 98.00, 98.00)
            ],
            "total": 381.00
        },
        {
            "filename": "sample_silpo.jpg",
            "store": "СУПЕРМАРКЕТ СІЛЬПО",
            "address": "м. Одеса, вул. Дерибасівська, 1",
            "date": "25.10.2026",
            "time": "18:45",
            "cashier": "Каса №04, Бондар К.А.",
            "fn": "ФН 5003847129",
            "zn": "ЗН СЛ12849501",
            "items": [
                ("Кава Lavazza Qualita Oro 250г", 1.0, 245.00, 245.00),
                ("Чизкейк Нью-Йорк Кондитерська", 1.0, 115.00, 115.00),
                ("Круасан з мигдалем 90г", 2.0, 36.50, 73.00),
                ("Вода Моршинська негазована 1.5л", 2.0, 24.00, 48.00),
                ("Банани Еквадор 1.45 кг", 1.45, 68.00, 98.60)
            ],
            "total": 579.60
        }
    ]

    for spec in receipts_spec:
        img_w, img_h = 560, 840
        paper = np.full((img_h, img_w, 3), 248, dtype=np.uint8)
        noise = np.random.normal(0, 4, paper.shape).astype(np.int16)
        paper = np.clip(paper.astype(np.int16) + noise, 0, 255).astype(np.uint8)

        pil_img = Image.fromarray(paper)
        draw = ImageDraw.Draw(pil_img)

        try:
            font_title = ImageFont.truetype("arial.ttf", 22)
            font_bold = ImageFont.truetype("arial.ttf", 16)
            font_regular = ImageFont.truetype("arial.ttf", 14)
            font_small = ImageFont.truetype("arial.ttf", 12)
        except Exception:
            font_title = font_bold = font_regular = font_small = ImageFont.load_default()

        y = 25
        draw.text((img_w // 2, y), spec["store"], fill=(20, 20, 20), font=font_title, anchor="mm")
        y += 28
        draw.text((img_w // 2, y), spec["address"], fill=(60, 60, 60), font=font_small, anchor="mm")
        y += 22
        draw.text((img_w // 2, y), "ФІСКАЛЬНИЙ ЧЕК", fill=(10, 10, 10), font=font_bold, anchor="mm")
        y += 20
        draw.line([(30, y), (img_w - 30, y)], fill=(80, 80, 80), width=1)
        y += 12

        draw.text((35, y), spec["cashier"], fill=(40, 40, 40), font=font_small)
        y += 18
        draw.text((35, y), f"ДАТА: {spec['date']}   ЧАС: {spec['time']}", fill=(20, 20, 20), font=font_regular)
        y += 18
        draw.text((35, y), f"{spec['fn']}   {spec['zn']}", fill=(40, 40, 40), font=font_small)
        y += 22
        draw.line([(30, y), (img_w - 30, y)], fill=(120, 120, 120), width=1)
        y += 15

        for item_name, qty, uprice, tprice in spec["items"]:
            draw.text((35, y), item_name, fill=(10, 10, 10), font=font_bold)
            y += 18
            qty_text = f"{qty} x {uprice:.2f} грн"
            draw.text((45, y), qty_text, fill=(70, 70, 70), font=font_small)
            total_item_text = f"{tprice:.2f} грн"
            draw.text((img_w - 40, y), total_item_text, fill=(10, 10, 10), font=font_bold, anchor="rm")
            y += 22

        y += 8
        draw.line([(30, y), (img_w - 30, y)], fill=(50, 50, 50), width=2)
        y += 22

        draw.text((35, y), "СУМА ДО СПЛАТИ:", fill=(10, 10, 10), font=font_bold)
        draw.text((img_w - 40, y), f"{spec['total']:.2f} ГРН", fill=(10, 10, 10), font=font_title, anchor="rm")
        y += 30
        draw.text((35, y), "ПДВ А = 20.00%:", fill=(60, 60, 60), font=font_small)
        draw.text((img_w - 40, y), f"{(spec['total'] * 0.2):.2f} ГРН", fill=(60, 60, 60), font=font_small, anchor="rm")
        y += 24
        draw.line([(30, y), (img_w - 30, y)], fill=(120, 120, 120), width=1)
        y += 15

        draw.text((img_w // 2, y), "ДЯКУЄМО ЗА ПОКУПКУ!", fill=(50, 50, 50), font=font_bold, anchor="mm")
        y += 25

        receipt_cv = np.array(pil_img)

        # Generate realistic QR code
        qr_size = 130
        qr_x = (img_w - qr_size) // 2
        qr_y = y
        cv2.rectangle(receipt_cv, (qr_x, qr_y), (qr_x + qr_size, qr_y + qr_size), (255, 255, 255), -1)
        
        for (ox, oy) in [(qr_x + 5, qr_y + 5), (qr_x + qr_size - 35, qr_y + 5), (qr_x + 5, qr_y + qr_size - 35)]:
            cv2.rectangle(receipt_cv, (ox, oy), (ox + 30, oy + 30), (0, 0, 0), -1)
            cv2.rectangle(receipt_cv, (ox + 5, oy + 5), (ox + 25, oy + 25), (255, 255, 255), -1)
            cv2.rectangle(receipt_cv, (ox + 10, oy + 10), (ox + 20, oy + 20), (0, 0, 0), -1)
            
        grid_rng = np.random.RandomState(42)
        grid = grid_rng.choice([0, 255], size=(16, 16), p=[0.5, 0.5]).astype(np.uint8)
        grid_resized = cv2.resize(grid, (qr_size - 20, qr_size - 20), interpolation=cv2.INTER_NEAREST)
        mask = (grid_resized == 0)
        receipt_cv[qr_y + 10:qr_y + 10 + qr_size - 20, qr_x + 10:qr_x + 10 + qr_size - 20][mask] = [0, 0, 0]

        # Place on wooden table background with slight perspective tilt
        bg_h, bg_w = 1000, 900
        table_bg = np.full((bg_h, bg_w, 3), (45, 52, 54), dtype=np.uint8)
        wood_noise = np.random.normal(0, 6, table_bg.shape).astype(np.int16)
        table_bg = np.clip(table_bg.astype(np.int16) + wood_noise, 0, 255).astype(np.uint8)

        pts1 = np.float32([[0, 0], [img_w, 0], [img_w, img_h], [0, img_h]])
        offset_x, offset_y = 170, 80
        pts2 = np.float32([
            [offset_x + 35, offset_y],
            [offset_x + img_w - 20, offset_y + 25],
            [offset_x + img_w + 15, offset_y + img_h - 15],
            [offset_x - 10, offset_y + img_h]
        ])
        matrix = cv2.getPerspectiveTransform(pts1, pts2)
        warped_receipt = cv2.warpPerspective(receipt_cv, matrix, (bg_w, bg_h))
        
        gray_w = cv2.cvtColor(warped_receipt, cv2.COLOR_BGR2GRAY)
        mask_r = (gray_w > 10)
        table_bg[mask_r] = warped_receipt[mask_r]

        out_path = samples_dir / spec["filename"]
        imwrite_unicode(out_path, table_bg)
        print(f"Generated sample receipt on desk: {out_path.name}")

if __name__ == "__main__":
    generate_sample_receipts()
