# tests/test_incidents.py
import pytest
from httpx import AsyncClient
from incident_service.app.main import app

@pytest.mark.asyncio
async def test_create_and_get_incident(monkeypatch):
    async with AsyncClient(app=app, base_url="http://test") as client:
        # create
        payload = {"title":"t1","description":"desc","severity":"low","priority":3,"incident_type":"other"}
        headers = {"Authorization": "Bearer mock-analyst"}
        r = await client.post("/api/v1/incidents", json=payload, headers=headers)
        assert r.status_code == 201
        data = r.json()
        assert "id" in data

        # get
        r2 = await client.get(f"/api/v1/incidents/{data['id']}", headers=headers)
        assert r2.status_code == 200
        got = r2.json()
        assert got["title"] == "t1"
