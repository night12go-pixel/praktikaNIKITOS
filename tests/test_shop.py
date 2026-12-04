"""Запуск: python -m unittest discover tests"""
import io
import os
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from app import create_app
from app.db import get_db

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64


class ShopTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create_app({"DB_PATH": os.path.join(self.tmp, "t.db"), "TESTING": True})
        self.c = self.app.test_client()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def token(self):
        html = self.c.get("/login").get_data(as_text=True)
        return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)

    def post(self, url, data=None, **kw):
        data = dict(data or {}, csrf_token=self.token())
        return self.c.post(url, data=data, **kw)

    def register(self, email="a@b.ru"):
        return self.post("/register", {"email": email, "name": "Аня", "password": "secret1"})

    def login_admin(self):
        return self.post("/login", {"email": "admin@shop.local", "password": "admin123"})

    def stock(self, pid):
        with self.app.app_context():
            return get_db().execute("SELECT stock FROM products WHERE id=?", (pid,)).fetchone()[0]

    # ---- каталог ----
    def test_catalog_has_images(self):
        html = self.c.get("/").get_data(as_text=True)
        self.assertGreaterEqual(html.count("<img"), 13)

    def test_seed_images_exist_on_disk(self):
        static = Path(self.app.static_folder)
        with self.app.app_context():
            for row in get_db().execute("SELECT image FROM products"):
                self.assertTrue((static / row["image"]).is_file(), row["image"])

    def test_search_and_sort(self):
        self.assertIn("Чистый код", self.c.get("/?q=чист").get_data(as_text=True))
        self.assertNotIn("Умные часы", self.c.get("/?q=чист").get_data(as_text=True))
        html = self.c.get("/?sort=price_asc").get_data(as_text=True)
        self.assertLess(html.index("Блокнот"), html.index("Умные часы"))

    # ---- безопасность ----
    def test_post_without_csrf_rejected(self):
        self.assertEqual(self.c.post("/cart/add/1", data={}).status_code, 400)

    def test_admin_requires_admin(self):
        self.assertEqual(self.c.get("/admin/").status_code, 302)       # аноним -> на вход
        self.register()
        self.assertEqual(self.c.get("/admin/").status_code, 403)       # обычный пользователь

    def test_wrong_password(self):
        r = self.post("/login", {"email": "admin@shop.local", "password": "bad"})
        self.assertEqual(r.status_code, 401)

    def test_open_redirect_blocked(self):
        r = self.post("/login", {"email": "admin@shop.local", "password": "admin123", "next": "//evil.com"})
        self.assertNotIn("evil.com", r.headers["Location"])

    # ---- корзина и заказ ----
    def test_cart_limited_by_stock(self):
        self.post("/cart/add/2", {"qty": 99})                          # у умных часов 8 шт.
        html = self.c.get("/cart").get_data(as_text=True)
        self.assertIn('value="8"', html)

    def test_checkout_decreases_stock(self):
        self.register()
        before = self.stock(1)
        self.post("/cart/add/1", {"qty": 2})
        r = self.post("/checkout", {"name": "Аня", "phone": "+7 900 123-45-67", "address": "ул. Ленина, 1"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.stock(1), before - 2)
        self.assertIn("Заказ №1", self.c.get("/orders/1").get_data(as_text=True))

    def test_cancel_restores_stock(self):
        self.register()
        before = self.stock(1)
        self.post("/cart/add/1", {"qty": 3})
        self.post("/checkout", {"name": "Аня", "phone": "+7 900 123-45-67", "address": "ул. Ленина, 1"})
        self.c.post("/logout", data={"csrf_token": self.token()})
        self.login_admin()
        self.post("/admin/orders/1/status", {"status": "cancelled"})
        self.assertEqual(self.stock(1), before)

    def test_checkout_validation(self):
        self.register()
        self.post("/cart/add/1")
        r = self.post("/checkout", {"name": "А", "phone": "abc", "address": "x"})
        self.assertEqual(r.status_code, 200)                           # форма вернулась с ошибками
        self.assertEqual(self.stock(1), 15)

    def test_user_cannot_see_foreign_order(self):
        self.register("a@b.ru")
        self.post("/cart/add/1")
        self.post("/checkout", {"name": "Аня", "phone": "+7 900 123-45-67", "address": "ул. Ленина, 1"})
        self.c.post("/logout", data={"csrf_token": self.token()})
        self.register("other@b.ru")
        self.assertEqual(self.c.get("/orders/1").status_code, 404)

    # ---- загрузка картинок ----
    def _upload(self, content, filename):
        return self.post("/admin/products/new", {
            "name": "Тест", "category_id": 1, "price": 100, "stock": 5, "active": "on",
            "image": (io.BytesIO(content), filename)}, content_type="multipart/form-data")

    def test_upload_valid_png(self):
        self.login_admin()
        r = self._upload(PNG, "pic.png")
        self.assertEqual(r.status_code, 302)
        with self.app.app_context():
            img = get_db().execute("SELECT image FROM products ORDER BY id DESC LIMIT 1").fetchone()[0]
        self.assertTrue(img.startswith("uploads/") and img.endswith(".png"))
        path = Path(self.app.static_folder) / img
        self.assertTrue(path.is_file())
        path.unlink()

    def test_upload_fake_image_rejected(self):
        self.login_admin()
        r = self._upload(b"<?php echo 1; ?>", "evil.png")             # расширение png, но внутри не картинка
        self.assertEqual(r.status_code, 400)


if __name__ == "__main__":
    unittest.main()
