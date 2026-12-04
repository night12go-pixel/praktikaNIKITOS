"""SQL для каталога. Все значения передаются параметрами (защита от SQL-инъекций)."""
from app.db import get_db

SORTS = {  # белый список: в ORDER BY параметры подставлять нельзя
    "new": "p.id DESC",
    "price_asc": "p.price ASC",
    "price_desc": "p.price DESC",
    "name": "p.name COLLATE NOCASE ASC",
}


def categories():
    return get_db().execute("SELECT * FROM categories ORDER BY name").fetchall()


def list_products(q="", category_id=None, sort="new", only_active=True):
    sql = ("SELECT p.*, c.name AS category FROM products p "
           "JOIN categories c ON c.id = p.category_id WHERE 1=1")
    args = []
    if only_active:
        sql += " AND p.active = 1"
    if q:
        sql += " AND (py_lower(p.name) LIKE ? OR py_lower(p.description) LIKE ?)"
        args += [f"%{q.lower()}%", f"%{q.lower()}%"]
    if category_id:
        sql += " AND p.category_id = ?"
        args.append(category_id)
    sql += " ORDER BY " + SORTS.get(sort, SORTS["new"])
    return get_db().execute(sql, args).fetchall()


def get(product_id):
    return get_db().execute(
        "SELECT p.*, c.name AS category FROM products p "
        "JOIN categories c ON c.id = p.category_id WHERE p.id = ?", (product_id,)
    ).fetchone()


def create(d):
    cur = get_db().execute(
        "INSERT INTO products (category_id, name, description, emoji, image, price, stock, active) "
        "VALUES (?,?,?,?,?,?,?,?)",
        (d["category_id"], d["name"], d["description"], d["emoji"], d.get("image") or "",
         d["price"], d["stock"], d["active"]),
    )
    return cur.lastrowid


def update(product_id, d):
    get_db().execute(
        "UPDATE products SET category_id=?, name=?, description=?, emoji=?, image=COALESCE(?, image), "
        "price=?, stock=?, active=? WHERE id=?",   # image=None -> оставить прежнюю картинку
        (d["category_id"], d["name"], d["description"], d["emoji"], d.get("image"),
         d["price"], d["stock"], d["active"], product_id),
    )
