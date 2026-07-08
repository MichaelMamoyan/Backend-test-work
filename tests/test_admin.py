async def test_admin_me(client, admin_token):
    resp = await client.get(
        "/admin/me", headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert resp.status_code == 200
    assert resp.json()["role"] == "admin"


async def test_admin_create_and_list_users(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    resp = await client.post(
        "/admin/users",
        headers=headers,
        json={"email": "new@test.com", "password": "pass123", "full_name": "New User"},
    )
    assert resp.status_code == 201
    assert resp.json()["email"] == "new@test.com"

    resp = await client.get("/admin/users", headers=headers)
    assert resp.status_code == 200
    emails = {u["email"] for u in resp.json()}
    assert "new@test.com" in emails
    # список приходит вместе со счетами
    created = next(u for u in resp.json() if u["email"] == "new@test.com")
    assert "accounts" in created and len(created["accounts"]) == 1


async def test_admin_update_user(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    created = await client.post(
        "/admin/users",
        headers=headers,
        json={"email": "upd@test.com", "password": "pass123", "full_name": "Old"},
    )
    user_id = created.json()["id"]

    resp = await client.put(
        f"/admin/users/{user_id}",
        headers=headers,
        json={"full_name": "New Name"},
    )
    assert resp.status_code == 200
    assert resp.json()["full_name"] == "New Name"


async def test_admin_delete_user(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    created = await client.post(
        "/admin/users",
        headers=headers,
        json={"email": "del@test.com", "password": "pass123", "full_name": "Del"},
    )
    user_id = created.json()["id"]

    resp = await client.delete(f"/admin/users/{user_id}", headers=headers)
    assert resp.status_code == 204

    # повторное удаление -> 404
    resp = await client.delete(f"/admin/users/{user_id}", headers=headers)
    assert resp.status_code == 404


async def test_regular_user_cannot_access_admin(client, user_token):
    token, _ = user_token
    resp = await client.get(
        "/admin/users", headers={"Authorization": f"Bearer {token}"}
    )
    assert resp.status_code == 403
