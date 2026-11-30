import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client():
    with TestClient(create_app()) as test_client:
        yield test_client


def sample_device(device_id: str = "RTR-101") -> dict[str, str]:
    return {
        "device_id": device_id,
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.1",
        "status": "online",
        "location": "North office",
    }


def test_health_and_openapi_contract(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok", "service": "netpulse"}
    paths = client.get("/openapi.json").json()["paths"]
    assert {"/health", "/devices", "/devices/{device_id}", "/devices/{device_id}/status", "/alerts"} <= paths.keys()


def test_register_list_and_duplicate_device(client: TestClient) -> None:
    created = client.post("/devices", json=sample_device())
    assert created.status_code == 201
    assert created.json()["device_id"] == "RTR-101"
    assert client.get("/devices").json() == [created.json()]
    assert client.post("/devices", json=sample_device()).status_code == 409


def test_invalid_ip_is_rejected(client: TestClient) -> None:
    payload = sample_device()
    payload["ip_address"] = "not-an-ip"
    assert client.post("/devices", json=payload).status_code == 422


def test_offline_transition_creates_alert_once(client: TestClient) -> None:
    client.post("/devices", json=sample_device())
    path = "/devices/RTR-101/status"

    assert client.patch(path, json={"status": "offline"}).json()["status"] == "offline"
    assert len(client.get("/alerts").json()) == 1
    client.patch(path, json={"status": "offline"})
    assert len(client.get("/alerts").json()) == 1
    client.patch(path, json={"status": "online"})
    client.patch(path, json={"status": "offline"})
    assert len(client.get("/alerts").json()) == 2


def test_missing_device_returns_not_found(client: TestClient) -> None:
    assert client.get("/devices/missing").status_code == 404
    assert client.patch("/devices/missing/status", json={"status": "offline"}).status_code == 404