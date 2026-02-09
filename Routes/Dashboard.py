"""Dashboard routes for authenticated users.

Provides a simple landing view and optional JSON stats payload.
"""

from flask import Blueprint, jsonify, render_template, request
from flask_login import current_user, login_required

from Database.mongo import db
from Models.User import ROLE_ACCESS
from Utils.feature_flags import load_feature_flags


dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


def _collect_stats() -> dict:
    """Aggregate lightweight counts; safe even if collections are empty."""
    return {
        "users": db.users.count_documents({}),
        "announcements": db.announcements.count_documents({}) if "announcements" in db.list_collection_names() else 0,
        "tickets": db.tickets.count_documents({}) if "tickets" in db.list_collection_names() else 0,
    }


@dashboard_bp.route("/", methods=["GET"])
@login_required
def index():
    stats = _collect_stats()
    flags = load_feature_flags()
    is_admin = getattr(current_user, "access", -1) >= ROLE_ACCESS.get("admin", 3)
 
    if request.args.get("format") == "json" or request.is_json:
        return jsonify({
            "status": "success",
            "user": current_user.to_public_dict() if hasattr(current_user, "to_public_dict") else {"registration": current_user.get_id()},
            "stats": stats,
            "flags": flags,
            "is_admin": is_admin,
        })
 
    return render_template(
        "dashboard/index.html",
        user=current_user,
        stats=stats,
        flags=flags,
        is_admin=is_admin,
    )
