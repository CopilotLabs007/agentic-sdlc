"""JWT authentication middleware: @require_auth decorator."""

import jwt
from functools import wraps
from flask import request, g, abort, current_app
from .services import auth_service
from .models import User
from .extensions import db


def require_auth(f):
    """Decorator that validates the Bearer JWT and sets g.current_user."""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            abort(401)
        token = auth_header.split(" ", 1)[1]
        try:
            payload = auth_service.decode_token(token)
        except jwt.ExpiredSignatureError:
            abort(401)
        except jwt.InvalidTokenError:
            abort(401)

        user = db.session.get(User, payload.get("sub"))
        if user is None:
            abort(401)
        g.current_user = user
        return f(*args, **kwargs)
    return decorated
