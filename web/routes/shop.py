from flask import Blueprint, abort, redirect, render_template
from flask_login import current_user, login_required

from data import db_session
from data.buy_item import BuyItem
from data.items import Item
from data.stores import Store
from data.want_buy_item import WantBuyItem

shop_bp = Blueprint("shop", __name__)


@shop_bp.route("/")
def index():
    """Главная витрина товаров."""
    with db_session.session_scope() as db_sess:
        items = db_sess.query(Item).all()
        return render_template("index.html", title="Товары", current_user=current_user, items=items)


@shop_bp.route("/item<int:id_item>", methods=["GET", "POST"])
def item_detail(id_item: int):
    """Карточка конкретного товара."""
    with db_session.session_scope() as db_sess:
        item = db_sess.get(Item, id_item)
        return render_template(
            "item.html",
            title="Предмет",
            current_user=current_user,
            item=item if item else "None",
        )


@shop_bp.route("/store_in_sity")
def store_in_sity():
    """Список магазинов по городам."""
    with db_session.session_scope() as db_sess:
        stores = db_sess.query(Store).all()
        return render_template(
            "store_in_sity.html",
            title="Наши магазины",
            current_user=current_user,
            stores=stores,
        )


@shop_bp.route("/wantbuyitem<int:id_item>", methods=["GET", "POST"])
@login_required
def want_buy_item(id_item: int):
    """Добавление товара в корзину."""
    with db_session.session_scope() as db_sess:
        item = db_sess.get(Item, id_item)
        if not item:
            abort(404)

        cart_item = WantBuyItem(
            id_original_item=item.id,
            name=item.name,
            price=item.price - item.price_down,
        )
        current_user.want_buy_list.append(cart_item)
        db_sess.merge(current_user)
        db_sess.commit()
    return redirect("/")


@shop_bp.route("/buyitem<int:id_item>", methods=["GET", "POST"])
@login_required
def buy_item(id_item: int):
    """Оформление покупки товара из корзины."""
    with db_session.session_scope() as db_sess:
        item = db_sess.get(Item, id_item)
        cart_item = (
            db_sess.query(WantBuyItem)
            .filter(WantBuyItem.id_original_item == id_item)
            .first()
        )
        if not item or not cart_item:
            abort(404)

        if cart_item.price <= current_user.balance and item.count > 0:
            purchased = BuyItem(
                id_original_item=item.id,
                name=item.name,
                price=item.price - item.price_down,
            )
            current_user.buy_list.append(purchased)
            item.count -= 1
            item.count_buy += 1
            db_sess.delete(cart_item)
            db_sess.merge(current_user)
            db_sess.commit()
    return redirect("/personal_account")


@shop_bp.route("/removewantitem<int:id_item>", methods=["GET", "POST"])
@login_required
def remove_want_item(id_item: int):
    """Удаление товара из корзины."""
    with db_session.session_scope() as db_sess:
        cart_item = (
            db_sess.query(WantBuyItem)
            .filter(WantBuyItem.id_original_item == id_item)
            .first()
        )
        if cart_item:
            db_sess.delete(cart_item)
            db_sess.merge(current_user)
            db_sess.commit()
    return redirect("/personal_account")
