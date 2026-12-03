from tests.conftest import TestingSession
from app.models import User


def test_register_hashes_password(client):
    r = client.post("/auth/register", json={"email": "a@example.com", "password": "password123"})
    assert r.status_code == 201
    assert "password" not in r.json()
    with TestingSession() as db:
        user = db.query(User).one()
        assert user.hashed_password != "password123"
        assert user.hashed_password.startswith("$2")


def test_register_duplicate(client):
    body = {"email": "a@example.com", "password": "password123"}
    client.post("/auth/register", json=body)
    assert client.post("/auth/register", json=body).status_code == 409


def test_login_and_me(client, user_headers):
    r = client.get("/auth/me", headers=user_headers)
    assert r.status_code == 200
    assert r.json()["email"] == "user@example.com"
    assert r.json()["role"] == "user"


def test_login_wrong_password(client):
    client.post("/auth/register", json={"email": "a@example.com", "password": "password123"})
    r = client.post("/auth/login", data={"username": "a@example.com", "password": "wrong-pass"})
    assert r.status_code == 401


def test_protected_requires_token(client):
    assert client.get("/projects").status_code == 401
    assert client.get("/auth/me", headers={"Authorization": "Bearer garbage"}).status_code == 401


def test_login_rate_limited(client):
    for _ in range(5):
        client.post("/auth/login", data={"username": "x@example.com", "password": "bad-password"})
    r = client.post("/auth/login", data={"username": "x@example.com", "password": "bad-password"})
    assert r.status_code == 429


def test_cors_explicit_origin(client):
    ok = client.options("/health", headers={"Origin": "http://localhost:3000", "Access-Control-Request-Method": "GET"})
    assert ok.headers.get("access-control-allow-origin") == "http://localhost:3000"
    bad = client.options("/health", headers={"Origin": "http://evil.example", "Access-Control-Request-Method": "GET"})
    assert "access-control-allow-origin" not in bad.headers
