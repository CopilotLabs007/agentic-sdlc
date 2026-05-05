"""User service: lookup and search helpers."""

from ..models import User


def find_by_email(email: str):
    """Return the User with the given email, or None."""
    return User.query.filter_by(email=email.lower()).first()


def search_users(query: str, limit: int = 5):
    """Return up to `limit` users whose email contains the query string."""
    return (
        User.query.filter(User.email.ilike(f"%{query}%"))
        .limit(limit)
        .all()
    )
