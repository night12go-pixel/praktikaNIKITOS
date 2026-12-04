"""SQL для пользователей."""
from app.db import get_db


def get(user_id):
    return get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def get_by_email(email):
    return get_db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()


def create(email, password_hash, name):
    cur = get_db().execute(
        "INSERT INTO users (email, password_hash, name) VALUES (?,?,?)", (email, password_hash, name)
    )
    return cur.lastrowid
