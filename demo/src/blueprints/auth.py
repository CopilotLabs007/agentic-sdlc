"""Auth blueprint: register and login endpoints."""

from flask import Blueprint, request, jsonify, abort
from ..models import User
from ..extensions import db
from ..services import auth_service

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    """Register a new user account."""
    data = request.get_json(silent=True) or {}

    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not name:
        abort(400, description="Name is required")
    if not email or "@" not in email:
        abort(400, description="A valid email address is required")
    if len(password) < 8:
        abort(400, description="Password must be at least 8 characters")

    if User.query.filter_by(email=email).first():
        abort(409, description="Email already registered")

    user = User(
        name=name,
        email=email,
        password_hash=auth_service.hash_password(password),
    )
    db.session.add(user)
    db.session.commit()

    token = auth_service.create_token(user.id, user.email)
    return jsonify({"user": user.to_dict(), "token": token}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """Authenticate an existing user and return a JWT."""
    data = request.get_json(silent=True) or {}

    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = User.query.filter_by(email=email).first()
    if user is None or not auth_service.verify_password(password, user.password_hash):
        abort(401, description="Invalid email or password")

    token = auth_service.create_token(user.id, user.email)
    return jsonify({"user": user.to_dict(), "token": token})
