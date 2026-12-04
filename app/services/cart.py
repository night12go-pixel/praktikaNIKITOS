"""Корзина хранится в сессии (cookie): {"id товара": количество}."""
from flask import has_request_context, session

from app.repositories import products


def _cart():
    return session.setdefault("cart", {})


def count():
    return sum(_cart().values()) if has_request_context() else 0


def add(product, qty=1):
    """Добавляет товар, но не больше остатка на складе. Возвращает фактически добавленное число."""
    cart = _cart()
    key = str(product["id"])
    new = min(cart.get(key, 0) + max(1, qty), product["stock"])
    added = new - cart.get(key, 0)
    if new > 0:
        cart[key] = new
    session.modified = True
    return added


def set_qty(product, qty):
    cart = _cart()
    qty = min(qty, product["stock"])
    if qty <= 0:
        cart.pop(str(product["id"]), None)
    else:
        cart[str(product["id"])] = qty
    session.modified = True


def remove(product_id):
    _cart().pop(str(product_id), None)
    session.modified = True


def clear():
    session["cart"] = {}


def detailed():
    """Список позиций с актуальными ценами из базы + общая сумма. Исчезнувшие товары пропускаются."""
    lines, total = [], 0
    for key, qty in list(_cart().items()):
        p = products.get(int(key))
        if p is None or not p["active"] or p["stock"] <= 0:
            _cart().pop(key, None)
            session.modified = True
            continue
        qty = min(qty, p["stock"])
        sub = p["price"] * qty
        lines.append({"product": p, "qty": qty, "subtotal": sub})
        total += sub
    return lines, total
