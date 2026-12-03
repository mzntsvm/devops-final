def test_users_forbidden_for_regular_user(client, user_headers):
    assert client.get("/users", headers=user_headers).status_code == 403


def test_users_allowed_for_admin(client, admin_headers):
    r = client.get("/users", headers=admin_headers)
    assert r.status_code == 200
    assert r.json()[0]["role"] == "admin"


def test_admin_can_delete_user(client, admin_headers, user_headers):
    me = client.get("/auth/me", headers=user_headers).json()
    assert client.delete(f"/users/{me['id']}", headers=admin_headers).status_code == 204
