"""Tests for health endpoint."""


def test_health_check(client):
    """Test that health endpoint returns OK status."""
    response = client.get("/api/v1/health")

    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "voxmood"
    assert data["version"] == "0.1.0"


def test_root_endpoint(client):
    """Test that root endpoint returns API info."""
    response = client.get("/")

    assert response.status_code == 200

    data = response.json()
    assert data["name"] == "VoxMood API"
    assert data["version"] == "0.1.0"
    assert "docs" in data
    assert "health" in data
