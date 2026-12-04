"""Заказы. Оформление и смена статуса выполняются в транзакции."""
from app.db import get_db, transaction

STATUSES = {
    "new": "Новый", "processing": "В обработке", "shipped": "Отправлен",
    "done": "Выполнен", "cancelled": "Отменён",
}


def create_order(user_id, lines, name, phone, address):
    """lines: [(product_id, qty)]. Проверяет остатки, списывает их и создаёт заказ."""
    db = get_db()
    with transaction(db):
        rows, total = [], 0
        for pid, qty in lines:
            p = db.execute("SELECT * FROM products WHERE id = ? AND active = 1", (pid,)).fetchone()
            if p is None:
                raise ValueError("Один из товаров больше недоступен.")
            if p["stock"] < qty:
                raise ValueError(f"Недостаточно на складе: «{p['name']}» (осталось {p['stock']}).")
            rows.append((p, qty))
            total += p["price"] * qty
        cur = db.execute(
            "INSERT INTO orders (user_id, status, total, name, phone, address) VALUES (?,?,?,?,?,?)",
            (user_id, "new", total, name, phone, address),
        )
        order_id = cur.lastrowid
        for p, qty in rows:
            db.execute(
                "INSERT INTO order_items (order_id, product_id, name, price, qty) VALUES (?,?,?,?,?)",
                (order_id, p["id"], p["name"], p["price"], qty),
            )
            db.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (qty, p["id"]))
    return order_id


def get(order_id):
    return get_db().execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()


def items(order_id):
    return get_db().execute("SELECT * FROM order_items WHERE order_id = ?", (order_id,)).fetchall()


def list_for_user(user_id):
    return get_db().execute(
        "SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC", (user_id,)
    ).fetchall()


def list_all(status=None):
    sql, args = "SELECT o.*, u.email FROM orders o JOIN users u ON u.id = o.user_id", []
    if status:
        sql += " WHERE o.status = ?"
        args.append(status)
    return get_db().execute(sql + " ORDER BY o.id DESC", args).fetchall()


def set_status(order_id, status):
    if status not in STATUSES:
        raise ValueError("Неизвестный статус.")
    db = get_db()
    with transaction(db):
        o = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        if o is None:
            raise ValueError("Заказ не найден.")
        if o["status"] == "cancelled" and status != "cancelled":
            raise ValueError("Отменённый заказ нельзя вернуть в работу.")
        if status == "cancelled" and o["status"] != "cancelled":   # возвращаем товар на склад
            for it in db.execute("SELECT * FROM order_items WHERE order_id = ?", (order_id,)):
                db.execute("UPDATE products SET stock = stock + ? WHERE id = ?", (it["qty"], it["product_id"]))
        db.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))


def stats():
    db = get_db()
    return {
        "orders": db.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
        "revenue": db.execute("SELECT COALESCE(SUM(total),0) FROM orders WHERE status != 'cancelled'").fetchone()[0],
        "low_stock": db.execute("SELECT COUNT(*) FROM products WHERE stock <= 5 AND active = 1").fetchone()[0],
    }
