"""Authentication routes: login, register, logout.

Uses bcrypt for password hashing and flask_login for session management.
Supports both JSON (API) and form-based flows.
"""

import re
import secrets
import string
from datetime import datetime, timezone
from typing import Any, Dict

import bcrypt
from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from Database.mongo import db
from Models.User import ROLE_ACCESS, User


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

MIN_PASSWORD_LENGTH = 8
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _normalize_email(value: str) -> str:
	return (value or "").strip().lower()


def _hash_password(password: str) -> str:
	return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _verify_password(password: str, hashed: str) -> bool:
	try:
		return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))
	except Exception:
		return False


def _error(message: str, status_code: int = 400, redirect_endpoint: str = "auth.login"):
	if request.is_json:
		return jsonify({"status": "error", "message": message}), status_code
	flash(message, "error")
	return redirect(url_for(redirect_endpoint))


def _success(message: str, status_code: int = 200, redirect_url: str | None = None, extra: Dict[str, Any] | None = None):
	payload = extra or {}
	if request.is_json:
		return jsonify({"status": "success", "message": message, **payload}), status_code
	flash(message, "success")
	if redirect_url:
		return redirect(redirect_url)
	return redirect(url_for("auth.login"))


def _generate_registration_id() -> str:
	prefix = "AWS_SCD26"
	while True:
		suffix = "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(6))
		reg_id = f"{prefix}-{suffix}"
		if not db.users.find_one({"registration": reg_id}):
			return reg_id


def _hydrate_user(record: Dict[str, Any]) -> User:
	return User.from_record(record)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
	if request.method == "GET":
		if current_user.is_authenticated:
			return redirect(url_for("dashboard.dashboard"))
		return render_template("auth/login.html")

	data = request.get_json(silent=True) or request.form
	email = _normalize_email(data.get("email", ""))
	password = data.get("password", "")

	if not email or not password:
		return _error("Email and password are required.")
	if not EMAIL_REGEX.match(email):
		return _error("Please provide a valid email address.")

	user_record = db.users.find_one({"email": email})
	if not user_record:
		return _error("Invalid email or password.")
	if user_record.get("status") == "suspended":
		return _error("Account is suspended.", status_code=403)

	hashed = user_record.get("password")
	if not hashed or not _verify_password(password, hashed):
		return _error("Invalid email or password.")

	user = _hydrate_user(user_record)
	login_user(user)

	if request.is_json:
		return jsonify({
			"status": "success",
			"message": "Logged in successfully.",
			"user": user.to_public_dict(),
		})

	return redirect(url_for("dashboard.index"))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
	if request.method == "GET":
		if current_user.is_authenticated:
			return redirect(url_for("dashboard.dashboard"))
		return render_template("auth/register.html")

	data = request.get_json(silent=True) or request.form

	first_name = (data.get("first_name") or "").strip()
	last_name = (data.get("last_name") or "").strip()
	email = _normalize_email(data.get("email", ""))
	password = data.get("password", "")
	number = (data.get("number") or "").strip()
	company = (data.get("company") or "").strip()
	role = (data.get("role") or "user").strip().lower()
	uid = (data.get("uid") or "").strip()

	if not all([first_name, last_name, email, password, number, company, role, uid]):
		return _error("All fields are required.")
	if not EMAIL_REGEX.match(email):
		return _error("Please provide a valid email address.")
	if len(password) < MIN_PASSWORD_LENGTH:
		return _error(f"Password must be at least {MIN_PASSWORD_LENGTH} characters.")
	if db.users.find_one({"email": email}):
		return _error("Email already registered.")

	registration_id = _generate_registration_id()
	hashed_password = _hash_password(password)
	now = datetime.now(timezone.utc)

	user_doc = {
		"registration": registration_id,
		"email": email,
		"first_name": first_name,
		"last_name": last_name,
		"password": hashed_password,
		"number": number,
		"company": company,
		"role": role,
		"access": ROLE_ACCESS.get(role, ROLE_ACCESS.get("attendee", 0)),
		"uid": uid,
		"status": "active",
		"created_at": now,
		"updated_at": now,
		"metadata": {},
		"tokens": [],
	}

	db.users.insert_one(user_doc)

	if request.is_json:
		return jsonify({
			"status": "success",
			"message": "Registered successfully.",
			"user": _hydrate_user(user_doc).to_public_dict(),
		}), 201

	flash("Registered successfully. Please log in.", "success")
	return redirect(url_for("auth.login"))


@auth_bp.route("/logout")
@login_required
def logout():
	logout_user()
	if request.is_json:
		return jsonify({"status": "success", "message": "Logged out."})
	flash("Logged out.", "success")
	return redirect(url_for("auth.login"))
