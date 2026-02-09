"""Feature flag helpers for site-wide toggles.

Stored in Mongo `config` collection under `_id: "feature_flags"`.
Ticket and pricing URLs are fixed at `/tickets`.
"""
from __future__ import annotations

from typing import Any, Dict
from Database.mongo import db

DEFAULT_FLAGS: Dict[str, Any] = {
    "tickets_live": False,
    "show_disclaimer": True,
    "dashboard_notice": "Your account is created. This is a ticketed event—please purchase a ticket to secure entry.",
    }


def load_feature_flags() -> Dict[str, Any]:
    doc = db.config.find_one({"_id": "feature_flags"}) if "config" in db.list_collection_names() else None
    data = doc.get("flags", {}) if doc else {}
    merged = {**DEFAULT_FLAGS, **data}
    return merged


def save_feature_flags(flags: Dict[str, Any]) -> None:
    """Persist feature flags while preserving unknown extras."""
    existing = load_feature_flags()
    to_store = {**existing, **flags}
    db.config.update_one(
        {"_id": "feature_flags"},
        {"$set": {"flags": to_store}},
        upsert=True,
    )
