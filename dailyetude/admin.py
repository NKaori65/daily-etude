from flask import Blueprint, abort, current_app, render_template
from flask_login import current_user

from .domain.admin import RECENT_DAYS, recent_start, username_mark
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


@bp.route("/usage")
def usage():
    if not is_admin():
        abort(404)
    start = recent_start(utcnow())
    others = User.id != current_user.id
    works = Work.user_id != current_user.id
    writers = Work.user_id.distinct()
    return render_template(
        "usage.html",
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