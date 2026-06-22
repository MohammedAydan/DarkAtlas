import pytest
from httpx import AsyncClient
from app.core.config import settings
from app.models.asset import AssetType, AssetStatus

HEADERS = {"X-API-KEY": settings.API_KEY}

@pytest.mark.asyncio
async def test_auth_required_for_writes(client: AsyncClient):
    # Try creating asset without X-API-KEY header
    res = await client.post("/api/v1/assets", json={
        "type": "domain",
        "value": "example.com",
        "source": "manual"
    })
    assert res.status_code == 403
    assert "missing" in res.json()["detail"].lower()

    # Try creating asset with wrong X-API-KEY header
    res = await client.post(
        "/api/v1/assets",
        json={"type": "domain", "value": "example.com", "source": "manual"},
        headers={"X-API-KEY": "wrong-key"}
    )
    assert res.status_code == 403
    assert "invalid" in res.json()["detail"].lower()

@pytest.mark.asyncio
async def test_create_and_get_asset(client: AsyncClient):
    # Create asset
    asset_data = {
        "type": "domain",
        "value": "google.com",
        "source": "subfinder",
        "tags": ["prod", "search"],
        "metadata": {"ip": "1.1.1.1", "owner": "google"}
    }
    res = await client.post("/api/v1/assets", json=asset_data, headers=HEADERS)
    assert res.status_code == 201
    created = res.json()
    assert created["value"] == "google.com"
    assert created["type"] == "domain"
    assert "id" in created
    assert created["metadata"] == {"ip": "1.1.1.1", "owner": "google"}

    # Get asset by ID
    get_res = await client.get(f"/api/v1/assets/{created['id']}")
    assert get_res.status_code == 200
    fetched = get_res.json()
    assert fetched["value"] == "google.com"

@pytest.mark.asyncio
async def test_update_asset(client: AsyncClient):
    # Create asset first
    res = await client.post("/api/v1/assets", json={
        "type": "subdomain",
        "value": "api.google.com",
        "source": "manual"
    }, headers=HEADERS)
    created = res.json()

    # Update asset
    update_data = {
        "status": "stale",
        "tags": ["api", "v1"],
        "metadata": {"env": "prod"}
    }
    up_res = await client.put(f"/api/v1/assets/{created['id']}", json=update_data, headers=HEADERS)
    assert up_res.status_code == 200
    updated = up_res.json()
    assert updated["status"] == "stale"
    assert "api" in updated["tags"]
    assert updated["metadata"] == {"env": "prod"}

@pytest.mark.asyncio
async def test_bulk_import_with_deduplication(client: AsyncClient):
    # Step 1: create a stale asset
    res_stale = await client.post("/api/v1/assets", json={
        "type": "ip",
        "value": "8.8.8.8",
        "status": "stale",
        "source": "dns",
        "tags": ["dns-server"],
        "metadata": {"provider": "google"}
    }, headers=HEADERS)
    stale_asset = res_stale.json()
    assert stale_asset["status"] == "stale"

    # Step 2: Import bulk records containing:
    # - New asset (yahoo.com)
    # - Duplicate asset (8.8.8.8) which is stale and should become active, and merge tags/metadata
    # - Malformed asset (missing 'source') which should fail individually (fault tolerance check)
    import_data = [
        {
            "type": "domain",
            "value": "yahoo.com",
            "source": "amass",
            "tags": ["news"],
            "metadata": {"category": "portal"}
        },
        {
            "type": "ip",
            "value": "8.8.8.8",
            "source": "shodan",
            "tags": ["public-dns"],
            "metadata": {"port": 53, "provider": "google"}
        },
        {
            "type": "domain",
            "value": "malformed.com"
            # Missing source - will fail validation
        }
    ]

    import_res = await client.post("/api/v1/assets/import", json=import_data, headers=HEADERS)
    assert import_res.status_code == 200
    result = import_res.json()
    assert result["success_count"] == 2
    assert result["failed_count"] == 1
    assert len(result["errors"]) == 1
    assert result["errors"][0]["index"] == 2

    # Verify duplicate (8.8.8.8) status is now active and tags/metadata are merged
    get_res = await client.get(f"/api/v1/assets/{stale_asset['id']}")
    assert get_res.status_code == 200
    updated_dns = get_res.json()
    assert updated_dns["status"] == "active"
    assert set(updated_dns["tags"]) == {"dns-server", "public-dns"}
    assert updated_dns["metadata"]["provider"] == "google"
    assert updated_dns["metadata"]["port"] == 53

@pytest.mark.asyncio
async def test_list_filtering_and_pagination(client: AsyncClient):
    import_data = [
        {"type": "domain", "value": "a.test.com", "source": "test", "status": "active"},
        {"type": "subdomain", "value": "b.test.com", "source": "test", "status": "stale"},
        {"type": "ip", "value": "192.168.1.1", "source": "test", "status": "active"}
    ]
    await client.post("/api/v1/assets/import", json=import_data, headers=HEADERS)

    # Filter by type=domain
    res = await client.get("/api/v1/assets?type=domain")
    assert res.status_code == 200
    for asset in res.json():
        if asset["source"] == "test":
            assert asset["type"] == "domain"

    # Filter by status=stale
    res = await client.get("/api/v1/assets?status=stale")
    assert res.status_code == 200
    for asset in res.json():
        if asset["source"] == "test":
            assert asset["status"] == "stale"

    # Partial search on value
    res = await client.get("/api/v1/assets?search=test.com")
    assert res.status_code == 200
    values = [a["value"] for a in res.json()]
    assert "a.test.com" in values
    assert "b.test.com" in values
    assert "192.168.1.1" not in values

@pytest.mark.asyncio
async def test_asset_relationships_and_graph(client: AsyncClient):
    # 1. Create two assets
    res1 = await client.post("/api/v1/assets", json={
        "type": "domain",
        "value": "target.com",
        "source": "manual"
    }, headers=HEADERS)
    asset1 = res1.json()

    res2 = await client.post("/api/v1/assets", json={
        "type": "subdomain",
        "value": "sub.target.com",
        "source": "manual"
    }, headers=HEADERS)
    asset2 = res2.json()

    # 2. Create relationship
    rel_data = {
        "source_asset_id": asset2["id"],
        "target_asset_id": asset1["id"],
        "relationship_type": "subdomain_to_domain"
    }
    rel_res = await client.post("/api/v1/assets/relationships", json=rel_data, headers=HEADERS)
    assert rel_res.status_code == 201
    created_rel = rel_res.json()
    assert created_rel["relationship_type"] == "subdomain_to_domain"

    # 3. Fetch graph of asset1
    graph_res = await client.get(f"/api/v1/assets/{asset1['id']}/graph")
    assert graph_res.status_code == 200
    graph = graph_res.json()
    assert graph["asset"]["id"] == asset1["id"]
    assert len(graph["relationships"]) == 1
    assert graph["relationships"][0]["id"] == created_rel["id"]
    assert len(graph["connected_assets"]) == 1
    assert graph["connected_assets"][0]["id"] == asset2["id"]
