"""Витрина: каталог, товар, корзина, оформление, заказы покупателя."""
import re

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from app.repositories import orders, products
from app.services import cart
from app.services.auth import login_required

bp = Blueprint("shop", __name__)
PHONE_RE = re.compile(r"^[\d+\-\s()]{6,20}$")


@bp.get("/")
def catalog():
    q = request.args.get("q", "").strip()[:60]
    category = request.args.get("category", type=int)
    sort = request.args.get("sort", "new")
    return render_template(
        "catalog.html", products=products.list_products(q, category, sort),
        categories=products.categories(), q=q, category=category, sort=sort,
    )


@bp.get("/product/<int:product_id>")
def product(product_id):
    p = products.get(product_id)
    if p is None or not p["active"]:
        abort(404)
    return render_template("product.html", p=p)


@bp.get("/cart")
def cart_view():
    lines, total = cart.detailed()
    return render_template("cart.html", lines=lines, total=total)


@bp.post("/cart/add/<int:product_id>")
def cart_add(product_id):
    p = products.get(product_id)
    if p is None or not p["active"]:
        abort(404)
    added = cart.add(p, request.form.get("qty", 1, type=int))
    flash(f"«{p['name']}» добавлен в корзину." if added else "Больше нет в наличии.", "ok" if added else "error")
    return redirect(url_for("shop.cart_view"))


@bp.post("/cart/update/<int:product_id>")
def cart_update(product_id):
    p = products.get(product_id)
    if p is None:
        abort(404)
    cart.set_qty(p, request.form.get("qty", 0, type=int))
    return redirect(url_for("shop.cart_view"))


@bp.post("/cart/remove/<int:product_id>")
def cart_remove(product_id):
    cart.remove(product_id)
    return redirect(url_for("shop.cart_view"))


@bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    lines, total = cart.detailed()
    if not lines:
        flash("Корзина пуста.", "error")
        return redirect(url_for("shop.cart_view"))
    form = {"name": g.user["name"], "phone": "", "address": ""}
    if request.method == "POST":
        form = {k: request.form.get(k, "").strip() for k in ("name", "phone", "address")}
        errors = []
        if not 2 <= len(form["name"]) <= 60:
            errors.append("Укажите имя (2–60 символов).")
        if not PHONE_RE.match(form["phone"]):
            errors.append("Телефон: от 6 до 20 символов, только цифры, +, -, пробелы, скобки.")
        if not 5 <= len(form["address"]) <= 200:
            errors.append("Укажите адрес доставки (5–200 символов).")
        if not errors:
            try:
                order_id = orders.create_order(
                    g.user["id"], [(l["product"]["id"], l["qty"]) for l in lines], **form)
            except ValueError as err:
                flash(str(err), "error")
                return redirect(url_for("shop.cart_view"))
            cart.clear()
            flash("Заказ оформлен! Спасибо за покупку.", "ok")
            return redirect(url_for("shop.order_view", order_id=order_id))
        for e in errors:
            flash(e, "error")
    return render_template("checkout.html", lines=lines, total=total, form=form)


@bp.get("/orders")
@login_required
def orders_list():
    return render_template("orders.html", orders=orders.list_for_user(g.user["id"]), statuses=orders.STATUSES)


@bp.get("/orders/<int:order_id>")
@login_required
def order_view(order_id):
    o = orders.get(order_id)
    if o is None or (o["user_id"] != g.user["id"] and not g.user["is_admin"]):
        abort(404)
    return render_template("order.html", o=o, items=orders.items(order_id), statuses=orders.STATUSES)
