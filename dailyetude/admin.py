from flask import Blueprint, abort, current_app, make_response, render_template, request
from flask_login import current_user

from .auth import LOCKED_MESSAGE, add_failure, clear_failures, count_failures
from .domain.admin import RECENT_DAYS, recent_start, username_mark
from .domain.backup import backup_filename, copy_database
from .domain.login_limit import is_locked
from .domain.timeutil import jst_date
from .models import User, Work, db, utcnow

bp = Blueprint("admin", __name__)


def is_admin():
    if not current_user.is_authenticated:
        return False
    return username_mark(current_user.username) == current_app.config["ADMIN_MARK"]


@bp.app_context_processor
def inject_is_admin():
    return {"is_admin": is_admin}


def count(target, *conditions):
    return db.session.execute(db.select(db.func.count(target)).where(*conditions)).scalar_one()


def render_usage(error=None, status=200):
    start = recent_start(utcnow())
    others = User.id != current_user.id
    works = Work.user_id != current_user.id
    writers = Work.user_id.distinct()
    html = render_template(
        "usage.html",
        error=error,
        recent_days=RECENT_DAYS,
        users=count(User.id, others),
        new_users=count(User.id, others, User.created_at >= start),
        writers=count(writers, works),
        recent_writers=count(writers, works, Work.saved_at >= start),
        works=count(Work.id, works),
        last_saved_at=db.session.execute(
            db.select(db.func.max(Work.saved_at)).where(works)
        ).scalar_one(),
    )
    return html, status


@bp.route("/usage")
def usage():
    if not is_admin():
        abort(404)
    return render_usage()


@bp.route("/usage/backup", methods=["POST"])
def backup():
    if not is_admin():
        abort(404)
    username = current_user.username
    if is_locked(count_failures(username)):
        return render_usage(LOCKED_MESSAGE, 429)
    if not current_user.check_password(request.form.get("password", "")):
        add_failure(username)
        return render_usage("パスワードが違います", 400)
    clear_failures(username)
    connection = db.engine.raw_connection()
    try:
        data = copy_database(connection.driver_connection)
    finally:
        connection.close()
    filename = backup_filename(jst_date(utcnow()))
    response = make_response(data)
    response.headers["Content-Type"] = "application/octet-stream"
    response.headers["Content-Disposition"] = f'attachment; filename="{filename}"'
    response.headers["Cache-Control"] = "no-store"
    return response