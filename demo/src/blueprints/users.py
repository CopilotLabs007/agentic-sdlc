"""Users blueprint: user search/lookup for assignee selection."""

from flask import Blueprint, request, jsonify, g
from ..middleware import require_auth
from ..services import user_service

users_bp = Blueprint("users", __name__)


@users_bp.route("", methods=["GET"])
@require_auth
def search_users():
    """Search registered users by email fragment (for assignee typeahead)."""
    q = (request.args.get("q") or "").strip()
    if len(q) < 2:
        return jsonify({"users": []})
    users = user_service.search_users(q)
    return jsonify({"users": [u.to_dict() for u in users]})
