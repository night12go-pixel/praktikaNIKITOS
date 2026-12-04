"""Админ-панель: заказы, товары, остатки. Доступ только is_admin=1."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app.repositories import orders, products
from app.services import images
from app.services.auth import admin_required

bp = Blueprint("admin", __name__)


@bp.get("/")
@admin_required
def dashboard():
    status = request.args.get("status")
    if status not in orders.STATUSES:
        status = None
    return render_template("admin/dashboard.html", orders=orders.list_all(status), stats=orders.stats(),
                           statuses=orders.STATUSES, current=status)


@bp.post("/orders/<int:order_id>/status")
@admin_required
def set_status(order_id):
    try:
        orders.set_status(order_id, request.form.get("status", ""))
        flash("Статус обновлён.", "ok")
    except ValueError as err:
        flash(str(err), "error")
    return redirect(url_for("shop.order_view", order_id=order_id))


@bp.get("/products")
@admin_required
def products_list():
    return render_template("admin/products.html", products=products.list_products(only_active=False, sort="name"))


def _read_form():
    f = request.form
    data = {
        "name": f.get("name", "").strip(), "description": f.get("description", "").strip(),
        "emoji": f.get("emoji", "").strip()[:4] or "📦",
        "category_id": f.get("category_id", type=int), "price": f.get("price", type=int),
        "stock": f.get("stock", type=int), "active": 1 if f.get("active") else 0,
    }
    errors = []
    data["image"] = None                       # None = не менять картинку
    upload = request.files.get("image")
    if upload and upload.filename:
        try:
            data["image"] = images.save_upload(upload)
        except ValueError as err:
            errors.append(str(err))
    if not 2 <= len(data["name"]) <= 80:
        errors.append("Название: 2–80 символов.")
    if data["price"] is None or data["price"] < 0:
        errors.append("Цена должна быть целым числом от 0.")
    if data["stock"] is None or data["stock"] < 0:
        errors.append("Остаток должен быть целым числом от 0.")
    if not any(c["id"] == data["category_id"] for c in products.categories()):
        errors.append("Выберите категорию.")
    return data, errors


@bp.route("/products/new", methods=["GET", "POST"])
@admin_required
def product_new():
    if request.method == "POST":
        data, errors = _read_form()
        if not errors:
            products.create(data)
            flash("Товар создан.", "ok")
            return redirect(url_for("admin.products_list"))
        images.delete_upload(data["image"])
        for e in errors:
            flash(e, "error")
        return render_template("admin/product_form.html", p=data, categories=products.categories(), is_new=True), 400
    blank = {"name": "", "description": "", "emoji": "📦", "image": "", "category_id": None, "price": 0, "stock": 0, "active": 1}
    return render_template("admin/product_form.html", p=blank, categories=products.categories(), is_new=True)


@bp.route("/products/<int:product_id>", methods=["GET", "POST"])
@admin_required
def product_edit(product_id):
    p = products.get(product_id)
    if p is None:
        abort(404)
    if request.method == "POST":
        data, errors = _read_form()
        if not errors:
            products.update(product_id, data)
            if data["image"]:                  # заменили картинку -> удаляем старую загрузку
                images.delete_upload(p["image"])
            flash("Товар сохранён.", "ok")
            return redirect(url_for("admin.products_list"))
        images.delete_upload(data["image"])     # вдруг файл сохранился, а другое поле неверно
        for e in errors:
            flash(e, "error")
        return render_template("admin/product_form.html", p={**data, "image": p["image"]}, categories=products.categories(), is_new=False), 400
    return render_template("admin/product_form.html", p=p, categories=products.categories(), is_new=False)
