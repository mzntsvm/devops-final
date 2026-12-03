from unittest.mock import patch

from tests.conftest import register_and_login


def test_project_crud(client, user_headers):
    r = client.post("/projects", json={"title": "P1", "description": "d"}, headers=user_headers)
    assert r.status_code == 201
    pid = r.json()["id"]
    assert len(client.get("/projects", headers=user_headers).json()) == 1
    assert client.get(f"/projects/{pid}", headers=user_headers).json()["title"] == "P1"
    assert client.delete(f"/projects/{pid}", headers=user_headers).status_code == 204
    assert client.get(f"/projects/{pid}", headers=user_headers).status_code == 404


def test_task_creation_enqueues_celery_job(client, user_headers):
    pid = client.post("/projects", json={"title": "P"}, headers=user_headers).json()["id"]
    with patch("app.modules.tasks.service.notify_task_created.delay") as delay:
        r = client.post(f"/projects/{pid}/tasks", json={"title": "Write report"}, headers=user_headers)
    assert r.status_code == 201
    delay.assert_called_once_with(r.json()["id"], "Write report", "user@example.com")


def test_task_creation_survives_broker_failure(client, user_headers):
    pid = client.post("/projects", json={"title": "P"}, headers=user_headers).json()["id"]
    with patch("app.modules.tasks.service.notify_task_created.delay", side_effect=ConnectionError):
        r = client.post(f"/projects/{pid}/tasks", json={"title": "T"}, headers=user_headers)
    assert r.status_code == 201


def test_task_update_and_list(client, user_headers):
    pid = client.post("/projects", json={"title": "P"}, headers=user_headers).json()["id"]
    with patch("app.modules.tasks.service.notify_task_created.delay"):
        tid = client.post(f"/projects/{pid}/tasks", json={"title": "T"}, headers=user_headers).json()["id"]
    r = client.patch(f"/tasks/{tid}", json={"done": True}, headers=user_headers)
    assert r.json()["done"] is True
    assert len(client.get(f"/projects/{pid}/tasks", headers=user_headers).json()) == 1


def test_cannot_access_foreign_project(client, user_headers):
    pid = client.post("/projects", json={"title": "Mine"}, headers=user_headers).json()["id"]
    other = register_and_login(client, "other@example.com")
    assert client.get(f"/projects/{pid}", headers=other).status_code == 404
    assert client.post(f"/projects/{pid}/tasks", json={"title": "x"}, headers=other).status_code == 404


def test_celery_task_function():
    from app.worker.tasks import notify_task_created
    assert "task #1" in notify_task_created.run(1, "T", "a@example.com")
