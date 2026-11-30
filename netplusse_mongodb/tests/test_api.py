import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.repositories.device_repository import InMemoryDeviceRepository


@pytest.fixture
def client():
    with TestClient(create_app(InMemoryDeviceRepository())) as test_client:
        yield test_client


def device_payload(**overrides):
    return {
        "device_id": "RTR-101",
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.1",
        "status": "online",
        "location": "North office",
        **overrides,
    }


def test_health_and_openapi_contract(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}
    paths = client.get("/openapi.json").json()["paths"]
    assert {"/health", "/devices", "/devices/{device_id}", "/devices/{device_id}/status", "/alerts"} <= paths.keys()


def test_register_list_and_duplicate_device(client: TestClient) -> None:
    created = client.post("/devices", json=device_payload())
    assert created.status_code == 201
    assert client.get("/devices").json() == [created.json()]
    assert client.post("/devices", json=device_payload()).status_code == 409


def test_invalid_ipv4_is_rejected(client: TestClient) -> None:
    assert client.post("/devices", json=device_payload(ip_address="not-an-ip")).status_code == 422
    assert client.post("/devices", json=device_payload(ip_address="2001:db8::1")).status_code == 422


def test_offline_transition_creates_one_alert(client: TestClient) -> None:
    client.post("/devices", json=device_payload())
    path = "/devices/RTR-101/status"
    assert client.patch(path, json={"status": "offline"}).json()["status"] == "offline"
    client.patch(path, json={"status": "offline"})
    assert len(client.get("/alerts").json()) == 1
    client.patch(path, json={"status": "online"})
    client.patch(path, json={"status": "offline"})
    assert len(client.get("/alerts").json()) == 2


def test_unknown_device_returns_not_found(client: TestClient) -> None:
    assert client.get("/devices/missing").status_code == 404
    assert client.patch("/devices/missing/status", json={"status": "offline"}).status_code == 404