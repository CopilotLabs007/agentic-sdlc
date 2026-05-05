"""Tests for the users blueprint (assignee search)."""

from .conftest import auth_headers


class TestUserSearch:
    def test_search_returns_matches(self, client, alice_token, bob):
        res = client.get("/api/users?q=bob", headers=auth_headers(alice_token))
        assert res.status_code == 200
        users = res.get_json()["users"]
        assert any(u["email"] == "bob@example.com" for u in users)

    def test_search_too_short(self, client, alice_token):
        res = client.get("/api/users?q=b", headers=auth_headers(alice_token))
        assert res.status_code == 200
        assert res.get_json()["users"] == []

    def test_search_requires_auth(self, client):
        res = client.get("/api/users?q=bob")
        assert res.status_code == 401

    def test_search_case_insensitive(self, client, alice_token, bob):
        res = client.get("/api/users?q=BOB", headers=auth_headers(alice_token))
        users = res.get_json()["users"]
        assert any(u["email"] == "bob@example.com" for u in users)
