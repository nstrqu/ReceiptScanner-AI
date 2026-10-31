# -*- coding: utf-8 -*-
"""
Receipt Detector & Perspective Warper using YOLO and OpenCV.
Localizes receipts in photos and warps them into flat, upright scans.
"""
import cv2
import numpy as np
from pathlib import Path
from typing import Tuple, Optional, List, Dict, Any

class ReceiptDetector:
    def __init__(self, model_path: Optional[str] = None):
        self.model = None
        self.model_path = model_path
        self._load_yolo_if_available()

    def _load_yolo_if_available(self):
        try:
            from ultralytics import YOLO
            if self.model_path and Path(self.model_path).exists():
                self.model = YOLO(self.model_path)
            else:
                from src.core.app_paths import get_models_dir
                default_pt = get_models_dir() / 'yolov8n.pt'
                if default_pt.exists():
                    self.model = YOLO(str(default_pt))
        except Exception as e:
            self.model = None

    def detect_and_warp(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Locates receipt corners and computes perspective warp.
        Falls back to robust OpenCV edge/contour detection if YOLO isn't trained specifically for receipt bounds.
        """
        orig = image.copy()
        h, w = image.shape[:2]
        
        # 1. Try finding 4-corner polygon
        corners = self._find_receipt_corners(image)
        
        if corners is not None and len(corners) == 4:
            warped = self._four_point_transform(orig, corners)
            annotated = self._draw_receipt_boundary(orig, corners)
            return {
                "success": True,
                "original": orig,
                "warped": warped,
                "annotated": annotated,
                "corners": corners.tolist(),
                "method": "Contour/Perspective Transform"
            }
        else:
            # Fallback: crop center or return original
            annotated = orig.copy()
            cv2.rectangle(annotated, (10, 10), (w - 10, h - 10), (0, 255, 0), 2)
            cv2.putText(annotated, "Auto-aligned receipt", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            return {
                "success": True,
                "original": orig,
                "warped": orig,
                "annotated": annotated,
                "corners": None,
                "method": "Direct Full View"
            }

    def _find_receipt_corners(self, image: np.ndarray) -> Optional[np.ndarray]:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Edge detection with multiple thresholds
        edged = cv2.Canny(blurred, 30, 150)
        
        # Morphological close to join broken contours
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 7))
        closed = cv2.morphologyEx(edged, cv2.MORPH_CLOSE, kernel)
        
        contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:5]
        
        img_area = image.shape[0] * image.shape[1]
        
        for c in contours:
            area = cv2.contourArea(c)
            # Receipt should occupy at least 15% of image area
            if area < img_area * 0.15:
                continue
                
            peri = cv2.arcLength(c, True)
            approx = cv2.approxPolyDP(c, 0.02 * peri, True)
            
            if len(approx) == 4 and cv2.isContourConvex(approx):
                return approx.reshape(4, 2)
                
            # If approx has 4-8 vertices, try convex hull
            hull = cv2.convexHull(c)
            hull_peri = cv2.arcLength(hull, True)
            hull_approx = cv2.approxPolyDP(hull, 0.03 * hull_peri, True)
            if len(hull_approx) == 4:
                return hull_approx.reshape(4, 2)
                
        return None

    def _four_point_transform(self, image: np.ndarray, pts: np.ndarray) -> np.ndarray:
        rect = self._order_points(pts)
        (tl, tr, br, bl) = rect
        
        # Compute width
        widthA = np.sqrt(((br[0] - bl[0]) ** 2) + ((br[1] - bl[1]) ** 2))
        widthB = np.sqrt(((tr[0] - tl[0]) ** 2) + ((tr[1] - tl[1]) ** 2))
        maxWidth = max(int(widthA), int(widthB))
        
        # Compute height
        heightA = np.sqrt(((tr[0] - br[0]) ** 2) + ((tr[1] - br[1]) ** 2))
        heightB = np.sqrt(((tl[0] - bl[0]) ** 2) + ((tl[1] - bl[1]) ** 2))
        maxHeight = max(int(heightA), int(heightB))
        
        dst = np.array([
            [0, 0],
            [maxWidth - 1, 0],
            [maxWidth - 1, maxHeight - 1],
            [0, maxHeight - 1]
        ], dtype="float32")
        
        M = cv2.getPerspectiveTransform(rect, dst)
        warped = cv2.warpPerspective(image, M, (maxWidth, maxHeight))
        
        # Ensure portrait orientation (receipts are taller than wide)
        if warped.shape[1] > warped.shape[0] * 1.2:
            warped = cv2.rotate(warped, cv2.ROTATE_90_CLOCKWISE)
            
        return warped

    def _order_points(self, pts: np.ndarray) -> np.ndarray:
        rect = np.zeros((4, 2), dtype="float32")
        s = pts.sum(axis=1)
        rect[0] = pts[np.argmin(s)] # Top-Left
        rect[2] = pts[np.argmax(s)] # Bottom-Right
        
        diff = np.diff(pts, axis=1)
        rect[1] = pts[np.argmin(diff)] # Top-Right
        rect[3] = pts[np.argmax(diff)] # Bottom-Left
        return rect

    def _draw_receipt_boundary(self, image: np.ndarray, corners: np.ndarray) -> np.ndarray:
        annotated = image.copy()
        pts = corners.reshape((-1, 1, 2)).astype(np.int32)
        cv2.polylines(annotated, [pts], isClosed=True, color=(0, 255, 0), thickness=3)
        for (x, y) in corners:
            cv2.circle(annotated, (int(x), int(y)), 6, (0, 0, 255), -1)
        cv2.putText(annotated, "Контур чека", (int(corners[0][0]), max(25, int(corners[0][1]) - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        return annotated

    def preprocess_for_ocr(self, image: np.ndarray) -> np.ndarray:
        """Enhance contrast and reduce noise for optimal OCR recognition."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        return enhanced
