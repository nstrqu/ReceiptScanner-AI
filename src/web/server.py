# -*- coding: utf-8 -*-
"""
Mobile Web Companion Server for Cross-Platform Receipt Scanner.
Allows smartphones (iPhone / Android) to capture receipts via native camera,
runs YOLO & OCR analysis on the PC, and syncs with SQLite database with user accounts.
"""
import io
import os
import sys
import base64
import socket
from pathlib import Path
from datetime import datetime
from flask import Flask, request, jsonify, render_template, session

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import cv2
import numpy as np
from src.core.image_utils import imread_unicode, imwrite_unicode
from src.core.receipt_detector import ReceiptDetector
from src.core.layout_analyzer import LayoutAnalyzer
from src.core.ocr_engine import OCREngine
from src.core.receipt_parser import ReceiptParser
from src.database.db_manager import DatabaseManager

app = Flask(__name__, template_folder="templates")
app.secret_key = "receipt_scanner_secret_2026_flask_session"
app.config['MAX_CONTENT_LENGTH'] = 32 * 1024 * 1024  # 32 MB max upload

db = DatabaseManager()
detector = ReceiptDetector()
analyzer = LayoutAnalyzer()
ocr_engine = OCREngine()
parser = ReceiptParser()

def get_local_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip

@app.route("/")
def index():
    user_id = session.get("user_id")
    username = session.get("username", "")
    return render_template(
        "index.html",
        local_ip=get_local_ip(),
        authenticated=bool(user_id),
        current_username=username or "Увійти"
    )

# ----------------- AUTHENTICATION API -----------------

@app.route("/api/auth/status", methods=["GET"])
def api_auth_status():
    user_id = session.get("user_id")
    username = session.get("username")
    if user_id:
        return jsonify({"authenticated": True, "user": {"id": user_id, "username": username}})
    return jsonify({"authenticated": False})

@app.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.json or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    user = db.verify_user(username, password)
    if user:
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        return jsonify({"success": True, "user": user})
    return jsonify({"success": False, "error": "Невірний логін або пароль"}), 401

@app.route("/api/auth/register", methods=["POST"])
def api_register():
    data = request.json or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")
    email = data.get("email", "").strip()

    success, msg, user_id = db.register_user(username, password, email)
    if success and user_id:
        session["user_id"] = user_id
        session["username"] = username
        return jsonify({"success": True, "user": {"id": user_id, "username": username, "email": email}})
    return jsonify({"success": False, "error": msg}), 400

@app.route("/api/auth/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"success": True})

@app.route("/api/auth/users", methods=["GET"])
def api_get_all_users():
    users = db.get_all_users()
    current_id = session.get("user_id", 1)
    return jsonify({"users": users, "current_user_id": current_id})

@app.route("/api/auth/switch", methods=["POST"])
def api_switch_user():
    data = request.json or {}
    user_id = data.get("user_id")
    if not user_id:
        return jsonify({"success": False, "error": "ID користувача обов'язковий"}), 400
    user = db.get_user_by_id(int(user_id))
    if user:
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        return jsonify({"success": True, "user": user})
    return jsonify({"success": False, "error": "Користувача не знайдено"}), 404

@app.route("/api/auth/update", methods=["POST"])
def api_update_profile():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"success": False, "error": "Не авторизовано"}), 401

    data = request.json or {}
    new_username = data.get("username", "").strip()
    new_email = data.get("email", "").strip()
    old_pwd = data.get("old_password", "")
    new_pwd = data.get("new_password", "")

    if new_username:
        ok, msg = db.update_user_profile(user_id, new_username, new_email)
        if not ok:
            return jsonify({"success": False, "error": msg}), 400
        session["username"] = new_username

    if new_pwd:
        if not old_pwd:
            return jsonify({"success": False, "error": "Введіть поточний пароль для зміни"}), 400
        ok, msg = db.update_user_password(user_id, old_pwd, new_pwd)
        if not ok:
            return jsonify({"success": False, "error": msg}), 400

    user = db.get_user_by_id(user_id)
    return jsonify({"success": True, "user": user})

# ----------------- SCANNER & OCR API -----------------

@app.route("/api/process_receipt", methods=["POST"])
def process_receipt():
    if "receipt_image" not in request.files:
        return jsonify({"success": False, "error": "Файл зображення не знайдено"}), 400

    file = request.files["receipt_image"]
    if file.filename == "":
        return jsonify({"success": False, "error": "Файл не вибрано"}), 400

    uploads_dir = BASE_DIR / "data" / "receipts"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    temp_filename = f"mobile_{int(datetime.now().timestamp())}.jpg"
    temp_path = uploads_dir / temp_filename

    in_memory = file.read()
    np_arr = np.frombuffer(in_memory, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    if img is None:
        return jsonify({"success": False, "error": "Не вдалося декодувати зображення"}), 400

    imwrite_unicode(temp_path, img)

    # 1. Detection & Warping
    det_res = detector.detect_and_warp(img)
    warped = det_res["warped"]

    # 2. Layout Analysis
    layout_res = analyzer.analyze_layout(warped)

    # 3. OCR Recognition
    ocr_res = ocr_engine.recognize_full(warped)

    # 4. Parsing
    parsed = parser.parse(layout_res, ocr_res)

    annotated_img = layout_res["annotated_image"]
    success, enc = cv2.imencode(".jpg", annotated_img)
    b64_annotated = base64.b64encode(enc).decode('utf-8') if success else ""

    return jsonify({
        "success": True,
        "image_path": str(temp_path),
        "annotated_b64": b64_annotated,
        "parsed": parsed
    })

@app.route("/api/save_receipt", methods=["POST"])
def save_receipt():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"success": False, "error": "Необхідно увійти в акаунт для збереження"}), 401

    data = request.json
    if not data:
        return jsonify({"success": False, "error": "Невірні дані"}), 400

    receipt_info = {
        "store_name": data.get("store_name", "Невідомий магазин"),
        "date": data.get("date", datetime.now().strftime("%Y-%m-%d")),
        "time": data.get("time", datetime.now().strftime("%H:%M")),
        "total_amount": float(data.get("total_amount", 0.0)),
        "category": data.get("category", "Продукти харчування"),
        "fiscal_number": data.get("fiscal_number", ""),
        "image_path": data.get("image_path", ""),
        "raw_text": data.get("raw_text", "")
    }
    raw_items = data.get("items", [])
    items = []
    for it in raw_items:
        qty = float(it.get("quantity", 1.0))
        unit_p = float(it.get("unit_price", it.get("price", 0.0)))
        total_p = float(it.get("total_price", it.get("total", qty * unit_p)))
        items.append({
            "name": it.get("name", "Товар"),
            "quantity": qty,
            "unit_price": unit_p,
            "total_price": total_p,
            "category": it.get("category", receipt_info["category"])
        })

    receipt_id = db.add_receipt(receipt_info, items, user_id=user_id)
    return jsonify({"success": True, "receipt_id": receipt_id})

@app.route("/api/stats", methods=["GET"])
def get_stats():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({
            "stats": {"total_spent": 0.0, "total_receipts": 0, "avg_receipt": 0.0, "top_category": "Немає"},
            "breakdown": [],
            "daily": [],
            "top_items": []
        })
    stats = db.get_summary_stats(user_id=user_id)
    breakdown = db.get_category_breakdown(user_id=user_id)
    daily = db.get_daily_expenses(user_id=user_id)
    top_items = db.get_top_items(5, user_id=user_id)
    return jsonify({
        "stats": stats,
        "breakdown": breakdown,
        "daily": daily,
        "top_items": top_items
    })

@app.route("/api/receipts", methods=["GET"])
def get_receipts():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"receipts": []})
    search = request.args.get("search", "")
    category = request.args.get("category", "")
    receipts = db.get_all_receipts(search=search, category=category, user_id=user_id)
    return jsonify({"receipts": receipts})

@app.route("/api/receipts/<int:receipt_id>", methods=["GET"])
def get_receipt_detail(receipt_id: int):
    user_id = session.get("user_id")
    if not user_id:
        return jsonify(
            {"success": False, "error": "Необхідно увійти в акаунт"}
        ), 401

    receipt = db.get_receipt_by_id(receipt_id, user_id=user_id)
    if not receipt:
        return jsonify(
            {"success": False, "error": "Чек не знайдено"}
        ), 404
    return jsonify({"success": True, "receipt": receipt})

@app.route("/api/receipts/<int:receipt_id>", methods=["DELETE"])
def delete_receipt(receipt_id: int):
    user_id = session.get("user_id")
    if not user_id:
        return jsonify(
            {"success": False, "error": "Необхідно увійти в акаунт"}
        ), 401

    if not db.delete_receipt(receipt_id, user_id=user_id):
        return jsonify(
            {"success": False, "error": "Чек не знайдено"}
        ), 404
    return jsonify({"success": True})

@app.route("/api/categories", methods=["GET"])
def get_categories():
    cats = db.get_categories()
    return jsonify({"categories": cats})

def start_mobile_server(host="0.0.0.0", port=5000):
    local_ip = get_local_ip()
    url = "http://" + local_ip + ":" + str(port)

    print("=" * 60)
    print("   MOBILE WEB COMPANION: SCANNER CHEKIV")
    print("=" * 60)
    print("\nLocal access: http://localhost:" + str(port))
    print("Smartphone Wi-Fi access: " + url)
    print("\nScan this QR code with your phone camera to connect:\n")

    try:
        import qrcode
        qr = qrcode.QRCode(border=1)
        qr.add_data(url)
        qr.make(fit=True)
        qr.print_ascii(invert=True)
    except Exception as e:
        print("QR error:", e)

    print("\nPress Ctrl+C to stop.")
    print("=" * 60)
    app.run(host=host, port=port, debug=False)

if __name__ == "__main__":
    start_mobile_server()
