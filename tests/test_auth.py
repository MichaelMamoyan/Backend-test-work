async def test_register_and_login(client):
    resp = await client.post(
        "/auth/register",
        json={"email": "a@test.com", "password": "secret", "full_name": "Alice"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == "a@test.com"
    assert data["full_name"] == "Alice"
    assert data["role"] == "user"

    resp = await client.post(
        "/auth/login",
        json={"email": "a@test.com", "password": "secret"},
    )
    assert resp.status_code == 200
    assert resp.json()["token_type"] == "bearer"
    assert resp.json()["access_token"]


async def test_login_wrong_password(client):
    await client.post(
        "/auth/register",
        json={"email": "b@test.com", "password": "secret", "full_name": "Bob"},
    )
    resp = await client.post(
        "/auth/login",
        json={"email": "b@test.com", "password": "wrong"},
    )
    assert resp.status_code == 401


async def test_register_duplicate_email(client):
    payload = {"email": "c@test.com", "password": "secret", "full_name": "Carl"}
    assert (await client.post("/auth/register", json=payload)).status_code == 200
    assert (await client.post("/auth/register", json=payload)).status_code == 400


async def test_me_requires_auth(client):
    assert (await client.get("/users/me")).status_code == 401


async def test_me_returns_current_user(client, user_token):
    token, _ = user_token
    resp = await client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["email"] == "user@test.com"


async def test_new_user_has_account(client, user_token):
    token, _ = user_token
    resp = await client.get(
        "/users/me/accounts", headers={"Authorization": f"Bearer {token}"}
    )
    assert resp.status_code == 200
    accounts = resp.json()
    assert len(accounts) == 1
    assert accounts[0]["balance"] == 0
