# utils/database.py
import sqlite3
from datetime import datetime
from config import DATABASE_FILE, logger

def get_connection():
    conn = sqlite3.connect(str(DATABASE_FILE))
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Создает таблицу bookings, если её нет"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            full_name TEXT,
            date TEXT,
            day_of_week TEXT,
            name TEXT,
            phone TEXT,
            created_at TEXT,
            status TEXT DEFAULT 'new'
        )
    """)
    conn.commit()
    conn.close()
    logger.info("🗄 База данных SQLite инициализирована")

def add_booking(booking_data: dict):
    """Добавляет заявку в базу"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO bookings (user_id, username, full_name, date, day_of_week, name, phone, created_at, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        booking_data['user_id'],
        booking_data['username'],
        booking_data['full_name'],
        booking_data['date'],
        booking_data['day_of_week'],
        booking_data['name'],
        booking_data['phone'],
        booking_data['created_at'],
        booking_data['status']
    ))
    conn.commit()
    last_id = cursor.lastrowid
    conn.close()
    return last_id

def get_all_bookings():
    """Возвращает все заявки"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bookings ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    # Преобразуем в список словарей для удобства
    return [dict(row) for row in rows]

def get_bookings_by_date(date_str: str):
    """Возвращает заявки за конкретную дату (по created_at)"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bookings WHERE created_at LIKE ?", (f"{date_str}%",))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_bookings_by_month(month_str: str):
    """Возвращает заявки за месяц"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bookings WHERE created_at LIKE ?", (f"{month_str}%",))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]