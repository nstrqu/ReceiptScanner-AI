# -*- coding: utf-8 -*-
"""
Cross-platform, Unicode-safe Image I/O utilities for OpenCV on Windows, Linux, and macOS.
Solves the Windows OpenCV Cyrillic/non-ASCII filepath bug.
"""
import cv2
import numpy as np
from pathlib import Path
from typing import Optional

def imread_unicode(file_path: str | Path, flags: int = cv2.IMREAD_COLOR) -> Optional[np.ndarray]:
    """Safely read image from path containing Unicode/Cyrillic characters."""
    path = Path(file_path)
    if not path.exists():
        return None
    try:
        data = np.fromfile(str(path), dtype=np.uint8)
        return cv2.imdecode(data, flags)
    except Exception as e:
        print(f"[image_utils] Error reading {path}: {e}")
        return None

def imwrite_unicode(file_path: str | Path, img: np.ndarray, ext: str = ".jpg") -> bool:
    """Safely write image to path containing Unicode/Cyrillic characters."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        suffix = path.suffix or ext
        success, encoded = cv2.imencode(suffix, img)
        if success:
            encoded.tofile(str(path))
            return True
        return False
    except Exception as e:
        print(f"[image_utils] Error writing {path}: {e}")
        return False
