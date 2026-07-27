def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_get_devices_stub(client):
    response = client.get("/api/v1/devices/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
