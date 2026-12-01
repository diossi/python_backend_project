# Clothing Store — Интернет-магазин одежды (Flask + SQLAlchemy)

Веб-приложение интернет-магазина одежды с личным кабинетом, корзиной, историей покупок, управлением складом и REST API для работы с товарами.

## Стек технологий
- **Backend:** Python, Flask, Flask-Login, Flask-WTF
- **ORM и БД:** SQLAlchemy, SQLite
- **Frontend:** Jinja2, HTML/CSS, Bootstrap
- **Тестирование:** unittest

## Основной функционал
- **Каталог и витрина:** просмотр товаров на витрине и детальной карточки товара.
- **Пользовательский кабинет:** регистрация и авторизация, пополнение/вывод баланса, корзина, история покупок, просмотр точек продаж по городу.
- **Администрирование:** добавление и редактирование товаров, управление остатками на складе, управление точками магазинов.
- **REST API (`/api/items`):** получение списка товаров, получение товара по `id`, добавление и удаление товаров с авторизацией по заголовку `X-API-Key`.

## Структура проекта
```text
clothing_store-main/
├── .env.example
├── .gitignore
├── README.md
└── web/
    ├── lms.py              # Точка входа и сборка Flask-приложения (create_app)
    ├── requirements.txt    # Зависимости проекта
    ├── routes/             # Blueprint-модули (auth, shop, account, admin)
    ├── data/
    │   ├── api.py          # REST API blueprint (/api/items)
    │   ├── db_session.py   # Инициализация SQLAlchemy и контекстный менеджер сессий
    │   └── *.py            # ORM-модели (User, Item, Store, BuyItem, WantBuyItem и др.)
    ├── forms/              # WTForms-формы
    ├── templates/          # Jinja2-шаблоны
    ├── static/             # CSS, JS, изображения
    └── tests/              # Автотесты API и роутов (unittest)
```

## Запуск проекта

1. Перейдите в директорию `web` и установите зависимости:
   ```bash
   cd web
   pip install -r requirements.txt
   ```

2. (Опционально) Задайте переменные окружения из `.env.example`:
   - `SECRET_KEY` — секретный ключ Flask-сессий
   - `API_KEY` — ключ доступа для `POST` / `DELETE` запросов к `/api/items`
   - `PORT` — порт сервера (по умолчанию `5000`)

3. Запустите сервер:
   ```bash
   python lms.py
   ```
   Приложение будет доступно по адресу `http://127.0.0.1:5000`.

## Примеры REST API

- `GET /api/items` — список доступных на витрине товаров
- `GET /api/items/<id>` — информация о конкретном товаре
- `POST /api/items` — создание товара (заголовок `X-API-Key: <API_KEY>`)
- `DELETE /api/items/<id>` — удаление товара (заголовок `X-API-Key: <API_KEY>`)

## Запуск тестов
```bash
cd web
python -m unittest discover -s tests -v
```
