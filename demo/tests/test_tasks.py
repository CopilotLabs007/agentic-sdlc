"""Tests for task CRUD endpoints."""

import pytest
from .conftest import auth_headers


def create_task_for(client, token, **kwargs):
    payload = {"title": "Test task", "priority": "medium", **kwargs}
    return client.post("/api/tasks", json=payload, headers=auth_headers(token))


class TestCreateTask:
    def test_create_success(self, client, alice_token):
        res = create_task_for(client, alice_token, title="Buy groceries")
        assert res.status_code == 201
        data = res.get_json()
        assert data["task"]["title"] == "Buy groceries"
        assert data["task"]["status"] == "to-do"

    def test_create_requires_auth(self, client):
        res = client.post("/api/tasks", json={"title": "No auth"})
        assert res.status_code == 401

    def test_create_missing_title(self, client, alice_token):
        res = client.post("/api/tasks", json={"priority": "high"}, headers=auth_headers(alice_token))
        assert res.status_code == 400

    def test_create_title_too_long(self, client, alice_token):
        res = create_task_for(client, alice_token, title="x" * 201)
        assert res.status_code == 400

    def test_create_invalid_priority(self, client, alice_token):
        res = create_task_for(client, alice_token, priority="critical")
        assert res.status_code == 400

    def test_create_with_assignee(self, client, alice_token, bob):
        res = create_task_for(client, alice_token, assignee_email="bob@example.com")
        assert res.status_code == 201
        assert res.get_json()["task"]["assignee"]["email"] == "bob@example.com"

    def test_create_with_unknown_assignee(self, client, alice_token):
        res = create_task_for(client, alice_token, assignee_email="nobody@example.com")
        assert res.status_code == 400


class TestListTasks:
    def test_list_own_tasks(self, client, alice_token, alice):
        create_task_for(client, alice_token, title="Task A")
        create_task_for(client, alice_token, title="Task B")
        res = client.get("/api/tasks", headers=auth_headers(alice_token))
        assert res.status_code == 200
        assert len(res.get_json()["tasks"]) == 2

    def test_list_requires_auth(self, client):
        res = client.get("/api/tasks")
        assert res.status_code == 401

    def test_filter_by_status(self, client, alice_token):
        create_task_for(client, alice_token, title="Open")
        res = client.get("/api/tasks?status=to-do", headers=auth_headers(alice_token))
        assert res.status_code == 200
        tasks = res.get_json()["tasks"]
        assert all(t["status"] == "to-do" for t in tasks)

    def test_filter_by_priority(self, client, alice_token):
        create_task_for(client, alice_token, priority="high", title="Urgent")
        create_task_for(client, alice_token, priority="low", title="Later")
        res = client.get("/api/tasks?priority=high", headers=auth_headers(alice_token))
        assert all(t["priority"] == "high" for t in res.get_json()["tasks"])

    def test_keyword_search(self, client, alice_token):
        create_task_for(client, alice_token, title="Fix the login bug")
        create_task_for(client, alice_token, title="Write unit tests")
        res = client.get("/api/tasks?q=login", headers=auth_headers(alice_token))
        tasks = res.get_json()["tasks"]
        assert len(tasks) == 1
        assert "login" in tasks[0]["title"].lower()

    def test_invalid_status_filter(self, client, alice_token):
        res = client.get("/api/tasks?status=invalid", headers=auth_headers(alice_token))
        assert res.status_code == 400


class TestGetTask:
    def test_get_own_task(self, client, alice_token):
        create_res = create_task_for(client, alice_token, title="My Task")
        task_id = create_res.get_json()["task"]["id"]
        res = client.get(f"/api/tasks/{task_id}", headers=auth_headers(alice_token))
        assert res.status_code == 200

    def test_get_not_found(self, client, alice_token):
        res = client.get("/api/tasks/99999", headers=auth_headers(alice_token))
        assert res.status_code == 404

    def test_get_forbidden_for_other_user(self, client, alice_token, bob_token):
        create_res = create_task_for(client, alice_token, title="Alice task")
        task_id = create_res.get_json()["task"]["id"]
        res = client.get(f"/api/tasks/{task_id}", headers=auth_headers(bob_token))
        assert res.status_code == 403


class TestUpdateTask:
    def test_owner_can_update_all_fields(self, client, alice_token):
        create_res = create_task_for(client, alice_token, title="Original")
        task_id = create_res.get_json()["task"]["id"]
        res = client.put(f"/api/tasks/{task_id}",
                         json={"title": "Updated", "status": "done", "priority": "high"},
                         headers=auth_headers(alice_token))
        assert res.status_code == 200
        task = res.get_json()["task"]
        assert task["title"] == "Updated"
        assert task["status"] == "done"
        assert task["priority"] == "high"

    def test_assignee_can_update_status_only(self, client, alice_token, bob_token, bob):
        create_res = create_task_for(client, alice_token, title="Assigned task",
                                     assignee_email="bob@example.com")
        task_id = create_res.get_json()["task"]["id"]
        # Bob updates status
        res = client.put(f"/api/tasks/{task_id}",
                         json={"status": "in-progress"},
                         headers=auth_headers(bob_token))
        assert res.status_code == 200
        assert res.get_json()["task"]["status"] == "in-progress"
        # Bob cannot change title
        res2 = client.put(f"/api/tasks/{task_id}",
                          json={"title": "Bob changed title"},
                          headers=auth_headers(bob_token))
        # Title should not have changed (assignee-only update only changes status)
        task = client.get(f"/api/tasks/{task_id}", headers=auth_headers(bob_token)).get_json()["task"]
        assert task["title"] == "Assigned task"

    def test_unrelated_user_cannot_update(self, client, alice_token, bob_token):
        create_res = create_task_for(client, alice_token, title="Alice only")
        task_id = create_res.get_json()["task"]["id"]
        res = client.put(f"/api/tasks/{task_id}",
                         json={"title": "Hacked"},
                         headers=auth_headers(bob_token))
        assert res.status_code == 403


class TestDeleteTask:
    def test_owner_can_delete(self, client, alice_token):
        create_res = create_task_for(client, alice_token, title="Delete me")
        task_id = create_res.get_json()["task"]["id"]
        res = client.delete(f"/api/tasks/{task_id}", headers=auth_headers(alice_token))
        assert res.status_code == 200
        assert client.get(f"/api/tasks/{task_id}", headers=auth_headers(alice_token)).status_code == 404

    def test_non_owner_cannot_delete(self, client, alice_token, bob_token, bob):
        create_res = create_task_for(client, alice_token, title="Mine", assignee_email="bob@example.com")
        task_id = create_res.get_json()["task"]["id"]
        res = client.delete(f"/api/tasks/{task_id}", headers=auth_headers(bob_token))
        assert res.status_code == 403
