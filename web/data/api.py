import os

import flask
from flask import jsonify, make_response, request

from . import db_session
from .items import Item

blueprint = flask.Blueprint(
    "items_api",
    __name__,
    template_folder="templates",
)

REQUIRED_ITEM_FIELDS = ("name", "img", "price", "price_down", "size", "count", "type_wear")


def _is_authorized() -> bool:
    """Проверяет API-ключ из заголовка X-API-Key."""
    expected_key = os.environ.get("API_KEY", "dev-api-key")
    return request.headers.get("X-API-Key") == expected_key


@blueprint.route("/api/items", methods=["GET"])
def get_items():
    """Возвращает список товаров, доступных на витрине."""
    with db_session.session_scope() as db_sess:
        items = db_sess.query(Item).filter(Item.is_see.is_(True)).all()
        return jsonify({
            "items": [
                item.to_dict(only=("id", "name", "price", "price_down", "size", "type_wear"))
                for item in items
            ]
        })


@blueprint.route("/api/items/<int:item_id>", methods=["GET"])
def get_item(item_id: int):
    """Возвращает информацию о товаре по ID."""
    with db_session.session_scope() as db_sess:
        item = db_sess.get(Item, item_id)
        if not item:
            return make_response(jsonify({"error": "Товар не найден"}), 404)
        return jsonify({
            "item": item.to_dict(
                only=("id", "name", "price", "price_down", "size", "count", "type_wear", "is_see")
            )
        })


@blueprint.route("/api/items", methods=["POST"])
def create_item():
    """Создаёт новый товар через API."""
    if not _is_authorized():
        return make_response(jsonify({"error": "Ошибка доступа"}), 401)
    if not request.is_json or not request.json:
        return make_response(jsonify({"error": "Пустой или некорректный JSON-запрос"}), 400)
    if not all(key in request.json for key in REQUIRED_ITEM_FIELDS):
        return make_response(jsonify({"error": "Отсутствуют обязательные поля"}), 400)

    with db_session.session_scope() as db_sess:
        item = Item(
            name=request.json["name"],
            img=request.json["img"],
            price=request.json["price"],
            price_down=request.json["price_down"],
            size=request.json["size"],
            count=request.json["count"],
            type_wear=request.json["type_wear"],
            is_see=bool(request.json.get("is_see", True)),
        )
        db_sess.add(item)
        db_sess.commit()
        return make_response(jsonify({"id": item.id}), 201)


@blueprint.route("/api/items/<int:item_id>", methods=["DELETE"])
def delete_item(item_id: int):
    """Удаляет товар по ID."""
    if not _is_authorized():
        return make_response(jsonify({"error": "Ошибка доступа"}), 401)

    with db_session.session_scope() as db_sess:
        item = db_sess.get(Item, item_id)
        if not item:
            return make_response(jsonify({"error": "Товар не найден"}), 404)
        db_sess.delete(item)
        db_sess.commit()
        return jsonify({"success": "OK"})
