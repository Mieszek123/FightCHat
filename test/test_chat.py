from sqlalchemy import select

from app.models import ApiKey
from test_app import login, register
from conftest import TestSessionLocal

KEY = "gemini-testowy-klucz-1234"
CHAT = {"model": "gemini-3.5-flash-lite", "message": "hej"}


async def auth(client, email):
    await register(client, email, "password")
    token = (await login(client, email, "password")).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def add_key(client, headers, key=KEY):
    return await client.post(
        "/api-keys", json={"provider": "gemini", "key": key}, headers=headers
    )


async def test_api_key_is_encrypted_and_replaced(client):
    headers = await auth(client, "a@example.com")
    response = await add_key(client, headers)
    assert response.status_code == 200
    assert response.json()["last4"] == "1234"
    assert KEY not in response.text

    response = await add_key(client, headers, "gemini-testowy-klucz-5678")
    assert response.status_code == 200
    assert response.json()["last4"] == "5678"

    async with TestSessionLocal() as session:
        rows = (await session.scalars(select(ApiKey))).all()
    assert len(rows) == 1
    assert "klucz" not in rows[0].encrypted_key


async def test_chat_needs_own_key(client):
    owner = await auth(client, "a@example.com")
    await add_key(client, owner)
    other = await auth(client, "b@example.com")
    response = await client.post("/chat", json=CHAT, headers=other)
    assert response.status_code == 400


async def test_chat_unknown_model(client):
    headers = await auth(client, "a@example.com")
    response = await client.post(
        "/chat", json={"model": "string", "message": "hej"}, headers=headers
    )
    assert response.status_code == 422


async def test_chat_uses_users_key(client, monkeypatch):
    async def fake(message, model, api_key, base_url):
        assert api_key == KEY
        assert "googleapis.com" in base_url
        yield "odpowiedź "
        yield message

    monkeypatch.setattr("app.routes.chat_message", fake)
    headers = await auth(client, "a@example.com")
    await add_key(client, headers)
    response = await client.post("/chat", json=CHAT, headers=headers)
    assert response.status_code == 200
    assert response.text == "odpowiedź hej"


async def test_models_only_for_saved_keys(client):
    headers = await auth(client, "a@example.com")
    assert (await client.get("/models", headers=headers)).json() == []
    await add_key(client, headers)
    models = (await client.get("/models", headers=headers)).json()
    assert models and all(m["provider"] == "gemini" for m in models)
    other = await auth(client, "b@example.com")
    assert (await client.get("/models", headers=other)).json() == []


async def test_index(client):
    response = await client.get("/")
    assert response.status_code == 200
    assert "FightCHat" in response.text
