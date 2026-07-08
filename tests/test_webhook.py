from tests.utils import make_signature


async def _get_account_id(client, token):
    resp = await client.get(
        "/users/me/accounts", headers={"Authorization": f"Bearer {token}"}
    )
    return resp.json()[0]["id"]


async def test_webhook_credits_balance(client, user_token):
    token, user_id = user_token
    account_id = await _get_account_id(client, token)

    payload = {
        "transaction_id": "tx-1",
        "user_id": user_id,
        "account_id": account_id,
        "amount": 150,
        "signature": make_signature(account_id, 150, "tx-1", user_id),
    }
    resp = await client.post("/webhook/payment", json=payload)
    assert resp.status_code == 200
    assert resp.json()["balance"] == 150

    # баланс реально обновился
    accounts = await client.get(
        "/users/me/accounts", headers={"Authorization": f"Bearer {token}"}
    )
    assert accounts.json()[0]["balance"] == 150


async def test_webhook_is_idempotent(client, user_token):
    token, user_id = user_token
    account_id = await _get_account_id(client, token)
    payload = {
        "transaction_id": "tx-dup",
        "user_id": user_id,
        "account_id": account_id,
        "amount": 100,
        "signature": make_signature(account_id, 100, "tx-dup", user_id),
    }
    assert (await client.post("/webhook/payment", json=payload)).status_code == 200
    # повтор той же транзакции отклоняется, баланс не двоится
    assert (await client.post("/webhook/payment", json=payload)).status_code == 400

    accounts = await client.get(
        "/users/me/accounts", headers={"Authorization": f"Bearer {token}"}
    )
    assert accounts.json()[0]["balance"] == 100


async def test_webhook_bad_signature(client, user_token):
    token, user_id = user_token
    account_id = await _get_account_id(client, token)
    payload = {
        "transaction_id": "tx-bad",
        "user_id": user_id,
        "account_id": account_id,
        "amount": 100,
        "signature": "deadbeef",
    }
    resp = await client.post("/webhook/payment", json=payload)
    assert resp.status_code == 400
    assert resp.json()["detail"] == "Invalid signature"


async def test_webhook_creates_missing_account(client, user_token):
    token, user_id = user_token
    new_account_id = 999  # такого счёта ещё нет

    payload = {
        "transaction_id": "tx-new-acc",
        "user_id": user_id,
        "account_id": new_account_id,
        "amount": 200,
        "signature": make_signature(new_account_id, 200, "tx-new-acc", user_id),
    }
    resp = await client.post("/webhook/payment", json=payload)
    assert resp.status_code == 200
    assert resp.json()["balance"] == 200

    # у пользователя теперь два счёта
    accounts = await client.get(
        "/users/me/accounts", headers={"Authorization": f"Bearer {token}"}
    )
    ids = {a["id"] for a in accounts.json()}
    assert new_account_id in ids


async def test_webhook_unknown_user(client):
    payload = {
        "transaction_id": "tx-nouser",
        "user_id": 4242,
        "account_id": 1,
        "amount": 50,
        "signature": make_signature(1, 50, "tx-nouser", 4242),
    }
    resp = await client.post("/webhook/payment", json=payload)
    assert resp.status_code == 400
