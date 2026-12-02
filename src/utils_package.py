# -*- coding: utf-8 -*-
from pathlib import Path
import shutil

BASE_DIR = Path(__file__).resolve().parent.parent
dist_dir = BASE_DIR / 'dist' / 'ReceiptScanner'
zip_base = BASE_DIR / 'ReceiptScanner_Курсова_Робота'

if dist_dir.exists():
    print(f"Архівування {dist_dir.name}...")
    shutil.make_archive(str(zip_base), 'zip', root_dir=str(dist_dir.parent), base_dir='ReceiptScanner')
    zip_file = zip_base.with_suffix('.zip')
    if zip_file.exists():
        size_mb = round(zip_file.stat().st_size / (1024 * 1024), 1)
        print(f"Архів успішно створено: {zip_file.name} ({size_mb} МБ)")
else:
    print("Папка dist/ReceiptScanner не знайдена. Спочатку запустіть компіляцію.")
