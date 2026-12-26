from flask import (
    Blueprint, current_app, flash, redirect, render_template, request, url_for,
)
from flask_login import current_user, login_required, login_user, logout_user

from .domain.account import normalize_username, validate_password, validate_username
from .domain.login_limit import WINDOW_MINUTES, is_locked, window_start
from .models import Draft, LoginFailure, User, Work, db, utcnow

bp = Blueprint("auth", __name__)

LOCKED_MESSAGE = (
    f"パスワードの間違いが続いたため、止めています。{WINDOW_MINUTES}分ほど待ってから、もう一度試してください"
)


def find_user(username):
    return db.session.execute(
        db.select(User).filter_by(username=username)
    ).scalar_one_or_none()


def count_failures(username):
    return db.session.execute(
        db.select(db.func.count())
        .select_from(LoginFailure)
        .where(
            LoginFailure.username == username,
            LoginFailure.failed_at > window_start(utcnow()),
        )
    ).scalar_one()


def add_failure(username):
    db.session.execute(
        db.delete(LoginFailure).where(LoginFailure.failed_at <= window_start(utcnow()))
    )
    if validate_username(username) is None:
        db.session.add(LoginFailure(username=username))
    db.session.commit()


def clear_failures(username):
    db.session.execute(db.delete(LoginFailure).where(LoginFailure.username == username))
    db.session.commit()


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.host == "dailyetude.pythonanywhere.com":
        return redirect(url_for("main.index"))
    if request.method == "GET":
        return render_template("register.html", error=None, username="")
    username = normalize_username(request.form.get("username", ""))
    password = request.form.get("password", "")
    error = validate_username(username) or validate_password(password, username)
    if error is None and find_user(username) is not None:
        error = "そのユーザー名はすでに使われています"
    if error is not None:
        return render_template("register.html", error=error, username=username), 400
    user = User(username=username)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    login_user(user)
    return redirect(url_for("main.index"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html", error=None, username="")
    username = normalize_username(request.form.get("username", ""))
    password = request.form.get("password", "")
    if is_locked(count_failures(username)):
        return render_template("login.html", error=LOCKED_MESSAGE, username=username), 429
    user = find_user(username)
    if user is None or not user.check_password(password):
        add_failure(username)
        error = "ユーザー名かパスワードが違います"
        return render_template("login.html", error=error, username=username), 400
    clear_failures(username)
    login_user(user, remember=request.form.get("remember") == "on")
    return redirect(url_for("main.index"))


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.index"))


def render_account(error=None, status=200):
    return render_template("account.html", error=error), status


@bp.route("/account", methods=["GET", "POST"])
@login_required
def account():
    if request.method == "GET":
        return render_account()
    user = find_user(current_user.username)
    new_password = request.form.get("new_password", "")
    if is_locked(count_failures(user.username)):
        return render_account(LOCKED_MESSAGE, 429)
    if not user.check_password(request.form.get("current_password", "")):
        add_failure(user.username)
        return render_account("今のパスワードが違います", 400)
    if new_password != request.form.get("new_password_again", ""):
        return render_account("新しいパスワードの、2回の入力が違います", 400)
    error = validate_password(new_password, user.username)
    if error is not None:
        return render_account(error, 400)
    user.set_password(new_password)
    db.session.commit()
    clear_failures(user.username)
    remember = current_app.config["REMEMBER_COOKIE_NAME"] in request.cookies
    login_user(user, remember=remember)
    flash("パスワードを変更しました。ほかの端末でログインしている場合は、ログアウトされます。")
    return redirect(url_for("auth.account"))


@bp.route("/account/delete", methods=["POST"])
@login_required
def delete_account():
    user_id = current_user.id
    logout_user()
    db.session.execute(db.delete(Draft).where(Draft.user_id == user_id))
    db.session.execute(db.delete(Work).where(Work.user_id == user_id))
    db.session.execute(db.delete(User).where(User.id == user_id))
    db.session.commit()
    flash("退会しました。アカウントと、すべての作品・下書きを消しました。")
    return redirect(url_for("main.index"))