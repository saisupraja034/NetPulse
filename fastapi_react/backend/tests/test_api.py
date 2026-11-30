import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers.items import reset_items


@pytest.fixture
def client():
    reset_items()
    with TestClient(app) as test_client:
        yield test_client


def test_health_and_empty_inventory(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/items").json() == []


def test_vite_fallback_origin_is_allowed(client: TestClient) -> None:
    response = client.options(
        "/items",
        headers={
            "Origin": "http://127.0.0.1:5174",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5174"


def test_create_list_and_delete_item(client: TestClient) -> None:
    created = client.post("/items", json={"name": "Switch inventory", "description": "Closet A"})
    assert created.status_code == 201
    item = created.json()
    assert item["id"] == 1
    assert client.get("/items").json() == [item]
    assert client.delete(f"/items/{item['id']}").status_code == 204
    assert client.get("/items").json() == []


def test_invalid_item_and_missing_delete(client: TestClient) -> None:
    assert client.post("/items", json={"name": ""}).status_code == 422
    assert client.delete("/items/404").status_code == 404