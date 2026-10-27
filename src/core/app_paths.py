# -*- coding: utf-8 -*-
"""
Application Paths Utility.
Resolves root directory seamlessly whether running in standard Python or bundled with PyInstaller.
"""
import sys
from pathlib import Path

def get_app_dir() -> Path:
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).resolve().parent
    # src/core/app_paths.py -> src/core -> src -> project root
    return Path(__file__).resolve().parent.parent.parent

def get_data_dir() -> Path:
    d = get_app_dir() / 'data'
    d.mkdir(parents=True, exist_ok=True)
    return d

def get_db_path() -> Path:
    return get_data_dir() / 'receipts.db'

def get_samples_dir() -> Path:
    d = get_data_dir() / 'samples'
    d.mkdir(parents=True, exist_ok=True)
    return d

def get_models_dir() -> Path:
    d = get_app_dir() / 'models'
    d.mkdir(parents=True, exist_ok=True)
    return d
