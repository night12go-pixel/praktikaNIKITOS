"""Фабрика приложения: собирает Flask, базу, защиту и маршруты."""
from flask import Flask, g, session

from app import config


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=config.SECRET_KEY, DB_PATH=config.DB_PATH,
        ADMIN_EMAIL=config.ADMIN_EMAIL, ADMIN_PASSWORD=config.ADMIN_PASSWORD,
        MAX_CONTENT_LENGTH=4 * 1024 * 1024,      # запрос больше 4 МБ отклоняется сразу
    )
    if overrides:
        app.config.update(overrides)

    from app import db, security
    from app.repositories import users
    from app.routes import admin, auth, shop
    from app.services import cart

    db.init_app(app)
    security.init_app(app)
    app.register_blueprint(shop.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(admin.bp, url_prefix="/admin")

    @app.before_request
    def load_user():
        uid = session.get("user_id")
        g.user = users.get(uid) if uid else None

    @app.context_processor
    def inject():
        return {"user": g.get("user"), "cart_count": cart.count()}

    @app.errorhandler(413)
    def too_big(_e):
        return "Файл слишком большой (максимум 2 МБ).", 413

    @app.template_filter("money")
    def money(value):
        return f"{int(value):,}".replace(",", "\u00a0") + "\u00a0₽"

    return app
