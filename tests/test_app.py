from litestar.testing import TestClient

from litestar_template.app import create_app


def test_health_check() -> None:
    with TestClient(app=create_app()) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


def test_item_crud_flow() -> None:
    with TestClient(app=create_app()) as client:
        created = client.post("/items", json={"name": "Widget", "description": "A widget"})
        assert created.status_code == 201
        item = created.json()
        assert item["name"] == "Widget"

        listed = client.get("/items")
        assert listed.status_code == 200
        assert len(listed.json()) == 1

        fetched = client.get(f"/items/{item['id']}")
        assert fetched.status_code == 200

        deleted = client.delete(f"/items/{item['id']}")
        assert deleted.status_code == 204

        missing = client.get(f"/items/{item['id']}")
        assert missing.status_code == 404