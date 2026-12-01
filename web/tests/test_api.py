import os
import sys
import tempfile
import unittest

WEB_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if WEB_DIR not in sys.path:
    sys.path.insert(0, WEB_DIR)

# Используем отдельную временную БД для тестов
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp_db.close()
os.environ["DATABASE_PATH"] = _tmp_db.name
os.environ["API_KEY"] = "test-api-key"

from lms import app  # noqa: E402


class TestClothingStoreAPI(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_index_page(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)

    def test_public_pages(self):
        for route in ("/store_in_sity", "/login", "/register"):
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 200)

    def test_api_items_crud(self):
        resp = self.client.get("/api/items")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("items", resp.get_json())

        payload = {
            "name": "Худи",
            "img": "hoodie.png",
            "price": 3500,
            "price_down": 500,
            "size": "L",
            "count": 10,
            "type_wear": "Верхняя одежда",
            "is_see": True,
        }

        # Без ключа -> 401
        resp = self.client.post("/api/items", json=payload)
        self.assertEqual(resp.status_code, 401)

        # С ключом -> 201
        headers = {"X-API-Key": "test-api-key"}
        resp = self.client.post("/api/items", json=payload, headers=headers)
        self.assertEqual(resp.status_code, 201)
        item_id = resp.get_json()["id"]

        # Получение созданного товара
        resp = self.client.get(f"/api/items/{item_id}")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["item"]["name"], "Худи")

        # Удаление
        resp = self.client.delete(f"/api/items/{item_id}", headers=headers)
        self.assertEqual(resp.status_code, 200)

        # Повторное получение -> 404
        resp = self.client.get(f"/api/items/{item_id}")
        self.assertEqual(resp.status_code, 404)


if __name__ == "__main__":
    unittest.main()
