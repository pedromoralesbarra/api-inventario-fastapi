from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.database import get_connection, get_db, init_db
from app.main import app


@pytest.fixture()
def client(tmp_path: Path) -> Generator[TestClient]:
    db_path = tmp_path / "test_inventory.db"
    init_db(db_path)

    def override_get_db() -> Generator:
        connection = get_connection(db_path)
        try:
            yield connection
        finally:
            connection.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def create_sample_product(client: TestClient) -> dict:
    response = client.post(
        "/products",
        json={
            "name": "Notebook Lenovo",
            "description": "Equipo para oficina",
            "category": "computacion",
            "price": 599990,
            "stock": 10,
        },
    )

    assert response.status_code == 201
    return response.json()


def test_create_and_read_product(client: TestClient) -> None:
    product = create_sample_product(client)

    response = client.get(f"/products/{product['id']}")

    assert response.status_code == 200
    assert response.json()["name"] == "Notebook Lenovo"


def test_reject_duplicate_product_names(client: TestClient) -> None:
    create_sample_product(client)

    response = client.post(
        "/products",
        json={
            "name": "Notebook Lenovo",
            "description": "Otro equipo",
            "category": "computacion",
            "price": 450000,
            "stock": 3,
        },
    )

    assert response.status_code == 409


def test_update_stock(client: TestClient) -> None:
    product = create_sample_product(client)

    response = client.post(
        f"/products/{product['id']}/stock",
        json={"operation": "remove", "quantity": 4},
    )

    assert response.status_code == 200
    assert response.json()["stock"] == 6


def test_prevent_negative_stock(client: TestClient) -> None:
    product = create_sample_product(client)

    response = client.post(
        f"/products/{product['id']}/stock",
        json={"operation": "remove", "quantity": 99},
    )

    assert response.status_code == 400


def test_inventory_summary(client: TestClient) -> None:
    create_sample_product(client)

    response = client.get("/reports/summary")

    assert response.status_code == 200
    data = response.json()
    assert data["total_products"] == 1
    assert data["total_stock"] == 10
    assert data["inventory_value"] == 5999900


def test_filter_products_by_category(client: TestClient) -> None:
    create_sample_product(client)

    response = client.get("/products", params={"category": "computacion"})

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_api_key_protects_private_endpoints(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("INVENTORY_API_KEY", "test-secret")

    response = client.get("/products")
    assert response.status_code == 401

    authorized_response = client.get(
        "/products",
        headers={"X-API-Key": "test-secret"},
    )
    assert authorized_response.status_code == 200

    health_response = client.get("/health")
    assert health_response.status_code == 200
