# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
import sys

block_cipher = None

# In PyInstaller spec files, SPECPATH is predefined
BASE_DIR = Path(SPECPATH).resolve()

datas = [
    (str(BASE_DIR / 'data' / 'receipts.db'), 'data'),
    (str(BASE_DIR / 'data' / 'samples'), 'data/samples'),
    (str(BASE_DIR / 'src' / 'web' / 'templates'), 'src/web/templates'),
]

models_dir = BASE_DIR / 'models'
if models_dir.exists():
    datas.append((str(models_dir), 'models'))

hidden_imports = [
    'PySide6',
    'PySide6.QtCore',
    'PySide6.QtGui',
    'PySide6.QtWidgets',
    'ultralytics',
    'torch',
    'torchvision',
    'easyocr',
    'cv2',
    'numpy',
    'matplotlib',
    'matplotlib.backends.backend_qtagg',
    'pandas',
    'openpyxl',
    'flask',
    'qrcode',
    'sqlite3',
    'PIL',
    'PIL.Image',
]

a = Analysis(
    ['main.py'],
    pathex=[str(BASE_DIR)],
    binaries=[],
    datas=datas,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'IPython', 'pytest'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='ReceiptScanner',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='ReceiptScanner',
)
