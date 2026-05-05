"""pytest configuration and shared fixtures for the Task Management App."""

import pytest
from demo.src.app import create_app
from demo.src.extensions import db as _db
from demo.src.models import User, Task
from demo.src.services import auth_service


@pytest.fixture(scope="session")
def app():
    """Create application configured for testing (in-memory SQLite)."""
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SECRET_KEY": "test-secret-key",
        "JWT_TTL_SECONDS": 3600,
    })
    with app.app_context():
        _db.create_all()
        yield app
        _db.drop_all()


@pytest.fixture
def client(app):
    """Return a Flask test client."""
    return app.test_client()


@pytest.fixture(autouse=True)
def clean_db(app):
    """Truncate all tables between tests."""
    with app.app_context():
        yield
        _db.session.remove()
        for table in reversed(_db.metadata.sorted_tables):
            _db.session.execute(table.delete())
        _db.session.commit()


@pytest.fixture
def alice(app):
    """Create and return user Alice."""
    with app.app_context():
        user = User(
            name="Alice Admin",
            email="alice@example.com",
            password_hash=auth_service.hash_password("password123"),
        )
        _db.session.add(user)
        _db.session.commit()
        _db.session.refresh(user)
        return user


@pytest.fixture
def bob(app):
    """Create and return user Bob."""
    with app.app_context():
        user = User(
            name="Bob Builder",
            email="bob@example.com",
            password_hash=auth_service.hash_password("password456"),
        )
        _db.session.add(user)
        _db.session.commit()
        _db.session.refresh(user)
        return user


@pytest.fixture
def alice_token(app, alice):
    """Return a valid JWT for Alice."""
    with app.app_context():
        return auth_service.create_token(alice.id, alice.email)


@pytest.fixture
def bob_token(app, bob):
    """Return a valid JWT for Bob."""
    with app.app_context():
        return auth_service.create_token(bob.id, bob.email)


def auth_headers(token):
    """Return HTTP headers dict with Bearer token."""
    return {"Authorization": f"Bearer {token}"}
