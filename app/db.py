"""Работа с SQLite: схема, подключение на запрос, начальные данные."""
import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from flask import current_app, g
from werkzeug.security import generate_password_hash

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    name TEXT NOT NULL,
    is_admin INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL REFERENCES categories(id),
    name TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    emoji TEXT NOT NULL DEFAULT '📦',
    image TEXT NOT NULL DEFAULT '',
    price INTEGER NOT NULL CHECK (price >= 0),
    stock INTEGER NOT NULL CHECK (stock >= 0),
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    status TEXT NOT NULL DEFAULT 'new',
    total INTEGER NOT NULL,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    address TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL REFERENCES orders(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    name TEXT NOT NULL,
    price INTEGER NOT NULL,
    qty INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id);
CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id);
"""

SEED_FILE = Path(__file__).parent / "data" / "seed.json"


def get_db():
    """Одно подключение на запрос. isolation_level=None -> транзакциями управляем сами."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DB_PATH"], isolation_level=None)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
        # LIKE в SQLite нечувствителен к регистру только для латиницы; для кириллицы нужна своя функция
        g.db.create_function("py_lower", 1, lambda s: s.lower() if isinstance(s, str) else s)
    return g.db


def close_db(_exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


@contextmanager
def transaction(conn):
    """BEGIN IMMEDIATE блокирует запись, пока заказ оформляется: два покупателя не купят последний товар."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise


def init_app(app):
    app.teardown_appcontext(close_db)
    Path(app.config["DB_PATH"]).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(app.config["DB_PATH"])
    conn.executescript(SCHEMA)
    if conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0] == 0:
        seed = json.loads(SEED_FILE.read_text(encoding="utf-8"))
        for name in seed["categories"]:
            conn.execute("INSERT INTO categories (name) VALUES (?)", (name,))
        for p in seed["products"]:
            cat = conn.execute("SELECT id FROM categories WHERE name = ?", (p["category"],)).fetchone()[0]
            conn.execute(
                "INSERT INTO products (category_id, name, description, emoji, image, price, stock) VALUES (?,?,?,?,?,?,?)",
                (cat, p["name"], p["description"], p["emoji"], p["image"], p["price"], p["stock"]),
            )
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        conn.execute(
            "INSERT INTO users (email, password_hash, name, is_admin) VALUES (?,?,?,1)",
            (app.config["ADMIN_EMAIL"], generate_password_hash(app.config["ADMIN_PASSWORD"]), "Админ"),
        )
    conn.commit()
    conn.close()
