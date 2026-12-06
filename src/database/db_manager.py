# -*- coding: utf-8 -*-
"""
Database Manager for Receipt Scanner and Analytics.
Provides SQLite storage for receipts, line items, expense categories, and user accounts.
"""
import sqlite3
import hashlib
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple

from src.core.app_paths import get_db_path
DEFAULT_DB_PATH = get_db_path()

DEFAULT_CATEGORIES = [
    ("Продукти харчування", "#10B981", ""),
    ("Кафе та ресторани", "#F59E0B", ""),
    ("Аптека та здоров'я", "#EF4444", ""),
    ("Побутова хімія та дім", "#06B6D4", ""),
    ("Одяг та взуття", "#8B5CF6", ""),
    ("Електроніка та техніка", "#3B82F6", ""),
    ("Пальне та транспорт", "#64748B", ""),
    ("Інше", "#94A3B8", "")
]

def hash_password(password: str) -> str:
    """Hash password with application salt using SHA-256."""
    salt = "receipt_scanner_salt_2026_"
    return hashlib.sha256((salt + password).encode('utf-8')).hexdigest()

class DatabaseManager:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = Path(db_path) if db_path else DEFAULT_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.current_user_id: Optional[int] = None
        self.current_username: Optional[str] = None
        self.init_database()

    def set_current_user(self, user_id: Optional[int], username: Optional[str] = None):
        self.current_user_id = user_id
        if username:
            self.current_username = username
        elif user_id:
            u = self.get_user_by_id(user_id)
            if u:
                self.current_username = u['username']

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_database(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Users Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    email TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Categories Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    color TEXT DEFAULT '#3b82f6',
                    icon TEXT DEFAULT ''
                )
            """)

            # Receipts Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS receipts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER DEFAULT 1,
                    store_name TEXT NOT NULL,
                    date TEXT NOT NULL,
                    time TEXT DEFAULT '',
                    total_amount REAL NOT NULL,
                    category TEXT NOT NULL,
                    image_path TEXT,
                    qr_data TEXT,
                    fiscal_number TEXT,
                    raw_text TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                )
            """)

            # Receipt Items Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS receipt_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    receipt_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    quantity REAL DEFAULT 1.0,
                    unit_price REAL DEFAULT 0.0,
                    total_price REAL NOT NULL,
                    category TEXT,
                    FOREIGN KEY (receipt_id) REFERENCES receipts (id) ON DELETE CASCADE
                )
            """)

            # Ensure user_id column exists if table was created previously without it
            cursor.execute("PRAGMA table_info(receipts)")
            cols = [c[1] for c in cursor.fetchall()]
            if 'user_id' not in cols:
                cursor.execute("ALTER TABLE receipts ADD COLUMN user_id INTEGER DEFAULT 1")

            # Seed default categories if empty
            cursor.execute("SELECT COUNT(*) FROM categories")
            if cursor.fetchone()[0] == 0:
                cursor.executemany(
                    "INSERT INTO categories (name, color, icon) VALUES (?, ?, ?)",
                    DEFAULT_CATEGORIES
                )
            else:
                # Update colors & reset icons to minimalist style
                for cat_name, cat_color, cat_icon in DEFAULT_CATEGORIES:
                    cursor.execute(
                        "UPDATE categories SET color = ?, icon = ? WHERE name = ?",
                        (cat_color, cat_icon, cat_name)
                    )

            # No default accounts seeded automatically - users register their own accounts
            conn.commit()

    # ----------------- USER AUTHENTICATION METHODS -----------------

    def register_user(self, username: str, password: str, email: str = "") -> Tuple[bool, str, Optional[int]]:
        """Register a new user account with validation."""
        username = username.strip()
        if len(username) < 3:
            return False, "Логін повинен містити щонайменше 3 символи", None
        if len(password) < 4:
            return False, "Пароль повинен містити щонайменше 4 символи", None

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
            if cursor.fetchone():
                return False, f"Користувач '{username}' вже існує", None

            p_hash = hash_password(password)
            cursor.execute(
                "INSERT INTO users (username, password_hash, email) VALUES (?, ?, ?)",
                (username, p_hash, email.strip())
            )
            conn.commit()
            user_id = cursor.lastrowid
            return True, "Реєстрація успішна", user_id

    def verify_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """Verify user credentials and return user info dict or None."""
        username = username.strip()
        p_hash = hash_password(password)
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, username, email, created_at FROM users WHERE username = ? AND password_hash = ?",
                (username, p_hash)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, username, email, created_at FROM users WHERE id = ?", (user_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, username, email, created_at FROM users WHERE username = ?", (username.strip(),))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_all_users(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, username, email, created_at FROM users ORDER BY id ASC")
            return [dict(row) for row in cursor.fetchall()]

    def update_user_profile(self, user_id: int, new_username: str, new_email: str = "") -> Tuple[bool, str]:
        """Update username and email for a given user id."""
        new_username = new_username.strip()
        if len(new_username) < 3:
            return False, "Логін повинен містити щонайменше 3 символи"

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM users WHERE username = ? AND id != ?", (new_username, user_id))
            if cursor.fetchone():
                return False, f"Користувач з логіном '{new_username}' вже існує"

            cursor.execute(
                "UPDATE users SET username = ?, email = ? WHERE id = ?",
                (new_username, new_email.strip(), user_id)
            )
            conn.commit()
            if self.current_user_id == user_id:
                self.current_username = new_username
            return True, "Профіль успішно оновлено"

    def update_user_password(self, user_id: int, old_password: str, new_password: str) -> Tuple[bool, str]:
        """Update password for a user after verifying the old password."""
        if len(new_password) < 4:
            return False, "Новий пароль повинен містити щонайменше 4 символи"

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,))
            row = cursor.fetchone()
            if not row:
                return False, "Користувача не знайдено"

            old_hash = hash_password(old_password)
            if row['password_hash'] != old_hash:
                return False, "Поточний пароль введено невірно"

            new_hash = hash_password(new_password)
            cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_hash, user_id))
            conn.commit()
            return True, "Пароль успішно змінено"

    # ----------------- RECEIPTS & ITEMS METHODS -----------------

    def add_receipt(self, receipt_data: Dict[str, Any], items: List[Dict[str, Any]], user_id: Optional[int] = None) -> int:
        target_user = user_id if user_id is not None else (self.current_user_id or 1)
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO receipts (
                    user_id, store_name, date, time, total_amount, category,
                    image_path, qr_data, fiscal_number, raw_text
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                target_user,
                receipt_data.get('store_name', 'Невідомий магазин'),
                receipt_data.get('date', datetime.now().strftime('%Y-%m-%d')),
                receipt_data.get('time', datetime.now().strftime('%H:%M')),
                float(receipt_data.get('total_amount', 0.0)),
                receipt_data.get('category', 'Продукти харчування'),
                receipt_data.get('image_path', ''),
                receipt_data.get('qr_data', ''),
                receipt_data.get('fiscal_number', ''),
                receipt_data.get('raw_text', '')
            ))
            receipt_id = cursor.lastrowid
            for item in items:
                cursor.execute("""
                    INSERT INTO receipt_items (
                        receipt_id, name, quantity, unit_price, total_price, category
                    ) VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    receipt_id,
                    item.get('name', 'Товар'),
                    float(item.get('quantity', 1.0)),
                    float(item.get('unit_price', item.get('total_price', 0.0))),
                    float(item.get('total_price', 0.0)),
                    item.get('category', receipt_data.get('category', 'Інше'))
                ))
            conn.commit()
            return receipt_id

    def get_all_receipts(self, search: str = '', category: str = '', user_id: Optional[int] = None) -> List[Dict[str, Any]]:
        target_user = user_id if user_id is not None else self.current_user_id
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = """
                SELECT r.*, COUNT(ri.id) as items_count
                FROM receipts r
                LEFT JOIN receipt_items ri ON r.id = ri.receipt_id
                WHERE 1=1
            """
            params = []
            if target_user:
                query += " AND r.user_id = ?"
                params.append(target_user)
            if search:
                query += " AND (r.store_name LIKE ? OR r.fiscal_number LIKE ?)"
                wildcard = f"%{search}%"
                params.extend([wildcard, wildcard])
            if category and category != 'Всі категорії':
                query += " AND r.category = ?"
                params.append(category)
            query += " GROUP BY r.id ORDER BY r.date DESC, r.id DESC"
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def get_receipt_by_id(
        self, receipt_id: int, user_id: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        target_user = user_id if user_id is not None else self.current_user_id
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if target_user is not None:
                cursor.execute(
                    "SELECT * FROM receipts WHERE id = ? AND user_id = ?",
                    (receipt_id, target_user),
                )
            else:
                cursor.execute("SELECT * FROM receipts WHERE id = ?", (receipt_id,))
            receipt = cursor.fetchone()
            if not receipt:
                return None
            result = dict(receipt)
            cursor.execute("SELECT * FROM receipt_items WHERE receipt_id = ?", (receipt_id,))
            result['items'] = [dict(row) for row in cursor.fetchall()]
            return result

    def delete_receipt(self, receipt_id: int, user_id: Optional[int] = None) -> bool:
        target_user = user_id if user_id is not None else self.current_user_id
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if target_user is not None:
                cursor.execute("DELETE FROM receipts WHERE id = ? AND user_id = ?", (receipt_id, target_user))
            else:
                cursor.execute("DELETE FROM receipts WHERE id = ?", (receipt_id,))
            conn.commit()
            return cursor.rowcount > 0

    def get_categories(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM categories ORDER BY name")
            return [dict(row) for row in cursor.fetchall()]

    def get_summary_stats(self, start_date: str = '', end_date: str = '', user_id: Optional[int] = None) -> Dict[str, Any]:
        target_user = user_id if user_id is not None else self.current_user_id
        with self.get_connection() as conn:
            cursor = conn.cursor()
            where = "WHERE 1=1"
            params = []
            if target_user:
                where += " AND user_id = ?"
                params.append(target_user)
            if start_date:
                where += " AND date >= ?"
                params.append(start_date)
            if end_date:
                where += " AND date <= ?"
                params.append(end_date)

            cursor.execute(f"SELECT COUNT(*), COALESCE(SUM(total_amount), 0), COALESCE(AVG(total_amount), 0) FROM receipts {where}", params)
            count, total, avg = cursor.fetchone()

            cursor.execute(f"SELECT category, SUM(total_amount) as s FROM receipts {where} GROUP BY category ORDER BY s DESC LIMIT 1", params)
            top_cat_row = cursor.fetchone()
            top_cat = top_cat_row[0] if top_cat_row else "Немає даних"

            return {
                "total_receipts": count,
                "total_spent": round(total, 2),
                "avg_receipt": round(avg, 2),
                "top_category": top_cat
            }

    def get_category_breakdown(self, start_date: str = '', end_date: str = '', user_id: Optional[int] = None) -> List[Dict[str, Any]]:
        target_user = user_id if user_id is not None else self.current_user_id
        with self.get_connection() as conn:
            cursor = conn.cursor()
            where = "WHERE 1=1"
            params = []
            if target_user:
                where += " AND user_id = ?"
                params.append(target_user)
            if start_date:
                where += " AND date >= ?"
                params.append(start_date)
            if end_date:
                where += " AND date <= ?"
                params.append(end_date)

            cursor.execute(f"""
                SELECT category, COUNT(*) as count, SUM(total_amount) as total
                FROM receipts {where}
                GROUP BY category
                ORDER BY total DESC
            """, params)
            return [dict(row) for row in cursor.fetchall()]

    def get_daily_expenses(self, start_date: str = '', end_date: str = '', user_id: Optional[int] = None) -> List[Dict[str, Any]]:
        target_user = user_id if user_id is not None else self.current_user_id
        with self.get_connection() as conn:
            cursor = conn.cursor()
            where = "WHERE 1=1"
            params = []
            if target_user:
                where += " AND user_id = ?"
                params.append(target_user)
            if start_date:
                where += " AND date >= ?"
                params.append(start_date)
            if end_date:
                where += " AND date <= ?"
                params.append(end_date)

            cursor.execute(f"""
                SELECT date, SUM(total_amount) as total, COUNT(*) as count
                FROM receipts {where}
                GROUP BY date
                ORDER BY date ASC
            """, params)
            return [dict(row) for row in cursor.fetchall()]

    def get_top_items(self, limit: int = 5, user_id: Optional[int] = None) -> List[Dict[str, Any]]:
        target_user = user_id if user_id is not None else self.current_user_id
        with self.get_connection() as conn:
            cursor = conn.cursor()
            where = ""
            params = []
            if target_user:
                where = "WHERE r.user_id = ?"
                params.append(target_user)
            params.append(limit)

            cursor.execute(f"""
                SELECT ri.name, SUM(ri.total_price) as total_spent, SUM(ri.quantity) as total_qty, COUNT(*) as frequency
                FROM receipt_items ri
                JOIN receipts r ON ri.receipt_id = r.id
                {where}
                GROUP BY ri.name
                ORDER BY total_spent DESC
                LIMIT ?
            """, params)
            return [dict(row) for row in cursor.fetchall()]

