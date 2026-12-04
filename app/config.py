"""Настройки. Секреты можно переопределить переменными окружения."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = os.environ.get("SHOP_DB", str(BASE_DIR / "data" / "shop.db"))
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-change-me-before-deploy")
ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@shop.local")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")
