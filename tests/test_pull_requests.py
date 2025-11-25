import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_pr_conflict_when_already_exists(client: AsyncClient):
    _ = await client.post(
        "/team/add",
        json={
            "team_name": "conflict-team",
            "members": [
                {"user_id": "au1", "username": "Author", "is_active": True},
                {"user_id": "re1", "username": "Rev1", "is_active": True},
            ],
        },
    )

    payload = {
        "pull_request_id": "pr-conflict",
        "pull_request_name": "Initial",
        "author_id": "au1",
    }

    resp1 = await client.post("/pullRequest/create", json=payload)
    assert resp1.status_code == 201

    resp2 = await client.post("/pullRequest/create", json=payload)
    assert resp2.status_code == 409
    data = resp2.json()
    assert data["error"]["code"] == "PR_EXISTS"


@pytest.mark.asyncio
async def test_merge_not_found(client: AsyncClient):
    resp = await client.post(
        "/pullRequest/merge",
        json={"pull_request_id": "pr-does-not-exist"},
    )
    assert resp.status_code == 404
    data = resp.json()
    assert data["error"]["code"] == "NOT_FOUND"


@pytest.mark.asyncio
async def test_reassign_success(client: AsyncClient):
    _ = await client.post(
        "/team/add",
        json={
            "team_name": "reassign-team",
            "members": [
                {"user_id": "auth1", "username": "Author", "is_active": True},
                {"user_id": "rev1", "username": "Rev1", "is_active": True},
                {"user_id": "rev2", "username": "Rev2", "is_active": True},
                {"user_id": "rev3", "username": "Rev3", "is_active": True},
            ],
        },
    )

    resp = await client.post(
        "/pullRequest/create",
        json={
            "pull_request_id": "pr-reassign",
            "pull_request_name": "Feature",
            "author_id": "auth1",
        },
    )
    assert resp.status_code == 201
    pr = resp.json()["pr"]
    assigned = pr["assigned_reviewers"]
    assert len(assigned) >= 1
    old_reviewer = assigned[0]

    resp2 = await client.post(
        "/pullRequest/reassign",
        json={
            "pull_request_id": "pr-reassign",
            "old_user_id": old_reviewer,
        },
    )
    assert resp2.status_code == 200
    pr2 = resp2.json()["pr"]
    new_assigned = pr2["assigned_reviewers"]
    assert old_reviewer not in new_assigned
    assert len(new_assigned) >= 1
