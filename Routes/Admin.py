"""Admin manage hub for toggling site features.

Only accessible to admins (User.is_admin).
"""
from functools import wraps
from typing import Any, Dict

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from Models.User import ROLE_ACCESS
from Utils.feature_flags import load_feature_flags, save_feature_flags

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for("auth.login"))
        if getattr(current_user, "access", -1) < ROLE_ACCESS.get("admin", 3):
            flash("Admin access required.", "error")
            return redirect(url_for("dashboard.index"))
        return view_func(*args, **kwargs)

    return wrapper


@admin_bp.route("/manage", methods=["GET", "POST"])
@login_required
@admin_required
def manage_hub():
    flags = load_feature_flags()

    if request.method == "POST":
        form = request.form
        updated: Dict[str, Any] = {
            "tickets_live": form.get("tickets_live") == "on",
            "show_disclaimer": form.get("show_disclaimer") == "on",
            "dashboard_notice": form.get("dashboard_notice", flags.get("dashboard_notice", "")).strip(),
        }
        save_feature_flags(updated)
        flash("Settings updated.", "success")
        flags = load_feature_flags()

    return render_template("admin/manage.html", flags=flags)
