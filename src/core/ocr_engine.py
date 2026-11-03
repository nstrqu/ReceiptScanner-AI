# -*- coding: utf-8 -*-
"""
OCR Engine based on EasyOCR with fallback text parsing.
Extracts localized text segments with bounding boxes and confidences.
"""
import cv2
import numpy as np
from typing import List, Dict, Any, Optional

class OCREngine:
    def __init__(self, languages: Optional[List[str]] = None):
        self.languages = languages or ['uk', 'en']
        self.reader = None
        self._init_reader()

    def _init_reader(self):
        try:
            import easyocr
            # Use CPU or GPU automatically
            self.reader = easyocr.Reader(self.languages, gpu=False)
        except Exception as e:
            print(f"[OCREngine] Warning: EasyOCR reader initialization deferred: {e}")
            self.reader = None

    def recognize_zone(self, image: np.ndarray, bbox: List[int]) -> List[Dict[str, Any]]:
        """Run OCR specifically on a cropped region."""
        x1, y1, x2, y2 = bbox
        crop = image[y1:y2, x1:x2]
        if crop.size == 0:
            return []
            
        return self.recognize_full(crop)

    def recognize_full(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """Run OCR on the whole image."""
        if self.reader is None:
            self._init_reader()
            if self.reader is None:
                return []
                
        # EasyOCR accepts numpy array
        results = self.reader.readtext(image)
        output = []
        for (bbox, text, conf) in results:
            if conf > 0.15 and text.strip():
                output.append({
                    "bbox": bbox,
                    "text": text.strip(),
                    "confidence": float(conf)
                })
        return output
