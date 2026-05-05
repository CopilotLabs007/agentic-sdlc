"""Tests for authentication endpoints (register & login)."""

import pytest
from .conftest import auth_headers


class TestRegister:
    def test_register_success(self, client):
        res = client.post("/api/auth/register", json={
            "name": "Carol New",
            "email": "carol@example.com",
            "password": "secure123",
        })
        assert res.status_code == 201
        data = res.get_json()
        assert "token" in data
        assert data["user"]["email"] == "carol@example.com"

    def test_register_duplicate_email(self, client, alice):
        res = client.post("/api/auth/register", json={
            "name": "Alice Clone",
            "email": "alice@example.com",
            "password": "password123",
        })
        assert res.status_code == 409

    def test_register_missing_name(self, client):
        res = client.post("/api/auth/register", json={
            "email": "x@example.com",
            "password": "secure123",
        })
        assert res.status_code == 400

    def test_register_invalid_email(self, client):
        res = client.post("/api/auth/register", json={
            "name": "Bad Email",
            "email": "not-an-email",
            "password": "secure123",
        })
        assert res.status_code == 400

    def test_register_short_password(self, client):
        res = client.post("/api/auth/register", json={
            "name": "Short Pass",
            "email": "short@example.com",
            "password": "abc",
        })
        assert res.status_code == 400


class TestLogin:
    def test_login_success(self, client, alice):
        res = client.post("/api/auth/login", json={
            "email": "alice@example.com",
            "password": "password123",
        })
        assert res.status_code == 200
        assert "token" in res.get_json()

    def test_login_wrong_password(self, client, alice):
        res = client.post("/api/auth/login", json={
            "email": "alice@example.com",
            "password": "wrongpassword",
        })
        assert res.status_code == 401

    def test_login_unknown_user(self, client):
        res = client.post("/api/auth/login", json={
            "email": "nobody@example.com",
            "password": "password123",
        })
        assert res.status_code == 401

    def test_login_no_user_enumeration(self, client, alice):
        """Wrong password and unknown user must return the same error message."""
        res_bad_pass = client.post("/api/auth/login", json={
            "email": "alice@example.com", "password": "wrong"
        })
        res_no_user = client.post("/api/auth/login", json={
            "email": "nobody@example.com", "password": "wrong"
        })
        assert res_bad_pass.get_json()["error"] == res_no_user.get_json()["error"]
