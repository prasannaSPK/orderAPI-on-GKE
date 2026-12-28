import pytest
from fastapi.testclient import TestClient

from main import app, orders

client = TestClient(app)
VALID = {"item": "Pen", "quantity": 2, "email": "sam@example.com"}


@pytest.fixture(autouse=True)
def clear_orders():
    orders.clear()    # each test starts with no orders


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_order():
    response = client.post("/orders", json=VALID)
    assert response.status_code == 201
    assert response.json()["status"] == "pending"
    assert response.json()["item"] == "Pen"


@pytest.mark.parametrize(
    "field, value",
    [("item", ""), ("quantity", 0), ("email", "not-an-email")],
)
def test_create_order_rejects_bad_input(field, value):
    response = client.post("/orders", json={**VALID, field: value})
    assert response.status_code == 422


def test_get_order():
    created = client.post("/orders", json=VALID).json()
    response = client.get(f"/orders/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_get_missing_order():
    response = client.get("/orders/999")
    assert response.status_code == 404