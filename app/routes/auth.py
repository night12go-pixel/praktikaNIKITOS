"""Регистрация, вход, выход."""
import re

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from app.repositories import users

bp = Blueprint("auth", __name__)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _safe_next(target):
    """Редирект только на свои страницы (защита от open redirect)."""
    return target if target and target.startswith("/") and not target.startswith("//") else url_for("shop.catalog")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        name = request.form.get("name", "").strip()
        password = request.form.get("password", "")
        errors = []
        if not EMAIL_RE.match(email) or len(email) > 100:
            errors.append("Введите корректный email.")
        if not 2 <= len(name) <= 40:
            errors.append("Имя: 2–40 символов.")
        if len(password) < 6:
            errors.append("Пароль: минимум 6 символов.")
        if not errors and users.get_by_email(email):
            errors.append("Пользователь с таким email уже есть.")
        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("register.html", email=email, name=name), 400
        user_id = users.create(email, generate_password_hash(password), name)
        session.clear()
        session["user_id"] = user_id
        flash("Добро пожаловать!", "ok")
        return redirect(url_for("shop.catalog"))
    return render_template("register.html", email="", name="")


@bp.route("/login", methods=["GET", "POST"])
def login():
    next_url = request.values.get("next", "")
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        u = users.get_by_email(email)
        if u and check_password_hash(u["password_hash"], request.form.get("password", "")):
            session.clear()                       # новая сессия после входа
            session["user_id"] = u["id"]
            return redirect(_safe_next(next_url))
        flash("Неверный email или пароль.", "error")
        return render_template("login.html", email=email, next=next_url), 401
    return render_template("login.html", email="", next=next_url)


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("shop.catalog"))
