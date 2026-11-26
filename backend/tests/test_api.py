"""
Tests: API endpoints (health, events, dashboard, blocked IPs).
"""
import pytest
import pytest_asyncio


@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ONLINE"
    assert data["backend"] == "ONLINE"
    assert data["database"] == "CONNECTED"


@pytest.mark.asyncio
async def test_events_empty(client):
    resp = await client.get("/api/events")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 0
    assert data["events"] == []


@pytest.mark.asyncio
async def test_recent_events_empty(client):
    resp = await client.get("/api/events/recent")
    assert resp.status_code == 200
    assert resp.json() == []


@pytest.mark.asyncio
async def test_dashboard_stats_empty(client):
    resp = await client.get("/api/dashboard/stats")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_events"] == 0
    assert data["blocked_ips"] == 0
    assert "severity_distribution" in data
    assert "top_attacking_ips" in data


@pytest.mark.asyncio
async def test_blocked_ips_empty(client):
    resp = await client.get("/api/blocked-ips")
    assert resp.status_code == 200
    assert resp.json() == []


@pytest.mark.asyncio
async def test_event_not_found(client):
    resp = await client.get("/api/events/99999")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_ip_not_found(client):
    resp = await client.get("/api/ips/192.168.99.99")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_unblock_nonexistent_ip(client):
    resp = await client.post("/api/blocked-ips/192.168.0.1/unblock")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_export_csv_empty(client):
    resp = await client.get("/api/events/export?format=csv")
    assert resp.status_code == 200
    assert "text/csv" in resp.headers["content-type"]


@pytest.mark.asyncio
async def test_export_json_empty(client):
    resp = await client.get("/api/events/export?format=json")
    assert resp.status_code == 200
    assert "application/json" in resp.headers["content-type"]
