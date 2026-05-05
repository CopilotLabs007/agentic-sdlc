"""Tests for HTML view routes."""

from .conftest import auth_headers


class TestViews:
    def test_root_redirects(self, client):
        res = client.get("/")
        assert res.status_code in (301, 302)

    def test_login_page_renders(self, client):
        res = client.get("/login")
        assert res.status_code == 200
        assert b"Sign in" in res.data

    def test_register_page_renders(self, client):
        res = client.get("/register")
        assert res.status_code == 200
        assert b"Create your account" in res.data

    def test_dashboard_page_renders(self, client):
        res = client.get("/dashboard")
        assert res.status_code == 200

    def test_new_task_page_renders(self, client):
        res = client.get("/tasks/new")
        assert res.status_code == 200

    def test_health_endpoint(self, client):
        res = client.get("/health")
        assert res.status_code == 200
        assert res.get_json()["status"] == "ok"
