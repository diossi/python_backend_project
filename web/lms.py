import os

from flask import Flask
from flask_login import LoginManager

from data import api, db_session
from data.users import User
from routes.account import account_bp
from routes.admin import admin_bp
from routes.auth import auth_bp
from routes.shop import shop_bp


def create_app() -> Flask:
    """Создаёт и конфигурирует Flask-приложение."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.environ.get("DATABASE_PATH", os.path.join(base_dir, "db", "blogs.db"))
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    flask_app = Flask(__name__)
    flask_app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "dev-secret-key-change-in-prod"
    )

    login_manager = LoginManager()
    login_manager.init_app(flask_app)

    db_session.global_init(db_path)

    @login_manager.user_loader
    def load_user(user_id: str):
        with db_session.session_scope() as db_sess:
            return db_sess.get(User, int(user_id))

    flask_app.register_blueprint(auth_bp)
    flask_app.register_blueprint(shop_bp)
    flask_app.register_blueprint(account_bp)
    flask_app.register_blueprint(admin_bp)
    flask_app.register_blueprint(api.blueprint)

    return flask_app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(port=port, host="127.0.0.1")
