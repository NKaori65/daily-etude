import os
import secrets

from flask import Flask, render_template
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from .admin import bp as admin_bp
from .auth import bp as auth_bp
from .domain.admin import ADMIN_MARK
from .domain.keys import find_key
from .models import User, db
from .views import bp

DEV_ENCRYPTION_KEY = "ZGFpbHktZXR1ZGUtZGV2ZWxvcG1lbnQtb25seS1rZXk="

COOKIE_CONFIG = {
    "SESSION_COOKIE_NAME": "dailyetude_session",
    "SESSION_COOKIE_SECURE": True,
    "SESSION_COOKIE_SAMESITE": "Lax",
    "REMEMBER_COOKIE_NAME": "dailyetude_remember",
    "REMEMBER_COOKIE_SECURE": True,
    "REMEMBER_COOKIE_HTTPONLY": True,
    "REMEMBER_COOKIE_SAMESITE": "Lax",
}

login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "ログインしてください"
csrf = CSRFProtect()


@login_manager.user_loader
def load_user(user_id):
    number, _, mark = user_id.partition(":")
    user = db.session.get(User, int(number))
    if user is None or user.login_mark() != mark:
        return None
    return user


def page_not_found(error):
    return render_template(
        "error.html",
        heading="ページが見つかりません",
        message="URLが違うか、削除されたか、シェアが終わったページです。",
    ), 404


def bad_request(error):
    return render_template(
        "error.html",
        heading="操作できませんでした",
        message="前の画面に戻り、本文がある場合はコピーしてから、ページを読み込み直してください。",
    ), 400


def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "same-origin"
    return response


def set_secret_key(app, folder):
    app.config["SECRET_KEY"] = find_key(
        os.environ.get("DAILYETUDE_SECRET_KEY"),
        os.path.join(folder, "secret_key.txt"),
        secrets.token_hex,
    )


def create_app(test_config=None):
    app = Flask(__name__)
    os.makedirs(app.instance_path, exist_ok=True)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///dailyetude.sqlite3"
    app.config["ENCRYPTION_KEY"] = os.environ.get(
        "DAILYETUDE_ENCRYPTION_KEY", DEV_ENCRYPTION_KEY
    )
    app.config["WTF_CSRF_TIME_LIMIT"] = None
    app.config["ADMIN_MARK"] = ADMIN_MARK
    app.config.update(COOKIE_CONFIG)
    if test_config is None:
        set_secret_key(app, app.instance_path)
    else:
        app.config["SECRET_KEY"] = "test"
        app.config.update(test_config)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    with app.app_context():
        db.create_all()

    app.register_blueprint(bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_error_handler(404, page_not_found)
    app.register_error_handler(400, bad_request)
    app.after_request(add_security_headers)

    return app