import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "cardmarket_monitor.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            name TEXT NOT NULL,
            set_name TEXT,
            target_price REAL NOT NULL,
            min_condition TEXT DEFAULT 'NM',
            language TEXT,
            max_results INTEGER DEFAULT 10,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            watchlist_id INTEGER NOT NULL,
            card_name TEXT NOT NULL,
            set_name TEXT,
            price REAL NOT NULL,
            seller_name TEXT,
            condition TEXT,
            language TEXT,
            product_id INTEGER,
            checked_at TEXT NOT NULL,
            FOREIGN KEY (watchlist_id) REFERENCES watchlist(id)
        )
    """)

    conn.commit()
    conn.close()


def add_card(name, set_name, target_price, min_condition="NM", language=None,
             max_results=10, product_id=None):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO watchlist (product_id, name, set_name, target_price,
           min_condition, language, max_results, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (product_id, name, set_name, target_price, min_condition, language,
         max_results, datetime.utcnow().isoformat())
    )
    conn.commit()
    card_id = cursor.lastrowid
    conn.close()
    return card_id


def remove_card(card_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM watchlist WHERE id = ?", (card_id,))
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    return deleted > 0


def list_cards():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM watchlist ORDER BY id")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def get_card(card_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM watchlist WHERE id = ?", (card_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def record_price(watchlist_id, card_name, set_name, price, seller_name,
                 condition, language, product_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO price_history (watchlist_id, card_name, set_name, price,
           seller_name, condition, language, product_id, checked_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (watchlist_id, card_name, set_name, price, seller_name, condition,
         language, product_id, datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()


def get_price_history(watchlist_id, limit=50):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT * FROM price_history WHERE watchlist_id = ?
           ORDER BY checked_at DESC LIMIT ?""",
        (watchlist_id, limit)
    )
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows
