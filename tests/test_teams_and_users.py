import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_team_conflict_when_already_exists(client: AsyncClient):
    payload = {
        "team_name": "payments",
        "members": [
            {"user_id": "u1", "username": "Alice", "is_active": True},
        ],
    }

    resp1 = await client.post("/team/add", json=payload)
    assert resp1.status_code == 201

    resp2 = await client.post("/team/add", json=payload)
    assert resp2.status_code == 400
    data = resp2.json()
    assert "error" in data
    assert data["error"]["code"] == "TEAM_EXISTS"


@pytest.mark.asyncio
async def test_get_team_not_found(client: AsyncClient):
    resp = await client.get("/team/get", params={"team_name": "non-existent-team"})
    assert resp.status_code == 404
    data = resp.json()
    assert data["error"]["code"] == "NOT_FOUND"


@pytest.mark.asyncio
async def test_get_review_user_not_found(client: AsyncClient):
    resp = await client.get("/users/getReview", params={"user_id": "ghost-user"})
    assert resp.status_code == 404
    data = resp.json()
    assert data["error"]["code"] == "NOT_FOUND"
