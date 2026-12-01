from functools import wraps

from flask import Blueprint, abort, redirect, render_template, request
from flask_login import current_user, login_required

from data import db_session
from data.items import Item
from data.stores import Store
from forms.forms import AddItem, AddStore

admin_bp = Blueprint("admin", __name__)


def admin_required(view_func):
    """Декоратор проверки прав администратора."""
    @wraps(view_func)
    @login_required
    def wrapper(*args, **kwargs):
        if not current_user.is_admin:
            return render_template("no_permission.html", title="Недостаточно прав"), 403
        return view_func(*args, **kwargs)

    return wrapper


@admin_bp.route("/storage")
@admin_required
def storage():
    """Страница управления складом."""
    with db_session.session_scope() as db_sess:
        items = db_sess.query(Item).all()
        return render_template(
            "storage.html",
            title="Склад",
            current_user=current_user,
            items=items,
        )


@admin_bp.route("/additem<int:id_item>", methods=["GET", "POST"])
@admin_required
def add_item_count(id_item: int):
    """Увеличивает остаток товара на складе на 1."""
    with db_session.session_scope() as db_sess:
        item = db_sess.get(Item, id_item)
        if not item:
            abort(404)
        item.count += 1
        db_sess.commit()
    return redirect("/storage")


@admin_bp.route("/removeitem<int:id_item>", methods=["GET", "POST"])
@admin_required
def remove_item(id_item: int):
    """Уменьшает остаток товара на складе на 1."""
    with db_session.session_scope() as db_sess:
        item = db_sess.get(Item, id_item)
        if not item:
            abort(404)
        if item.count > 0:
            item.count -= 1
            db_sess.commit()
    return redirect("/storage")


@admin_bp.route("/changeitemsee<int:id_item>", methods=["GET", "POST"])
@admin_required
def change_item_see(id_item: int):
    """Переключает видимость товара на витрине."""
    with db_session.session_scope() as db_sess:
        item = db_sess.get(Item, id_item)
        if not item:
            abort(404)
        item.is_see = not item.is_see
        db_sess.commit()
    return redirect("/storage")


@admin_bp.route("/deleteitem<int:id_item>", methods=["GET", "POST"])
@admin_required
def delete_item(id_item: int):
    """Удаляет товар из базы данных."""
    with db_session.session_scope() as db_sess:
        item = db_sess.get(Item, id_item)
        if not item:
            abort(404)
        db_sess.delete(item)
        db_sess.commit()
    return redirect("/storage")


@admin_bp.route("/add_item", methods=["GET", "POST"])
@admin_required
def add_item():
    """Добавление нового товара."""
    form = AddItem()
    if form.validate_on_submit():
        with db_session.session_scope() as db_sess:
            item = Item(
                name=form.name.data,
                img=form.img.data,
                price=form.price.data,
                price_down=form.price_down.data,
                size=form.size.data,
                count=form.count.data,
                type_wear=form.type_wear.data,
            )
            db_sess.add(item)
            db_sess.commit()
            item_id = item.id
        return redirect(f"/item{item_id}")

    return render_template(
        "add_item.html",
        title="Добавление предмета",
        form=form,
        current_user=current_user,
    )


@admin_bp.route("/edit_item<int:item_id>", methods=["GET", "POST"])
@admin_required
def edit_item(item_id: int):
    """Редактирование существующего товара."""
    form = AddItem()
    with db_session.session_scope() as db_sess:
        item = db_sess.get(Item, item_id)
        if not item:
            abort(404)

        if request.method == "GET":
            form.name.data = item.name
            form.img.data = item.img
            form.price.data = item.price
            form.price_down.data = item.price_down
            form.size.data = item.size
            form.count.data = item.count
            form.type_wear.data = item.type_wear
        elif form.validate_on_submit():
            item.name = form.name.data
            item.img = form.img.data
            item.price = form.price.data
            item.price_down = form.price_down.data
            item.size = form.size.data
            item.count = form.count.data
            item.type_wear = form.type_wear.data
            db_sess.commit()
            return redirect("/")

    return render_template(
        "add_item.html",
        title="Редактирование предмета",
        form=form,
        current_user=current_user,
    )


@admin_bp.route("/add_store", methods=["GET", "POST"])
@admin_required
def add_store():
    """Добавление новой точки магазина."""
    form = AddStore()
    if form.validate_on_submit():
        with db_session.session_scope() as db_sess:
            store = Store(
                address=form.address.data,
                sity=form.sity.data,
                update=form.update.data,
            )
            db_sess.add(store)
            db_sess.commit()
        return redirect("/store_in_sity")

    return render_template(
        "add_store.html",
        title="Добавление магазина",
        form=form,
        current_user=current_user,
    )


@admin_bp.route("/delete_store<int:id_store>", methods=["GET", "POST"])
@admin_required
def delete_store(id_store: int):
    """Удаление точки магазина."""
    with db_session.session_scope() as db_sess:
        store = db_sess.get(Store, id_store)
        if not store:
            abort(404)
        db_sess.delete(store)
        db_sess.commit()
    return redirect("/store_in_sity")
