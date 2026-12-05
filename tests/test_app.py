import pytest
from litestar.testing import TestClient

from litestar_template.app import create_app


def test_health_check() -> None:
    with TestClient(app=create_app()) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


@pytest.mark.skip(reason="Requires PostgreSQL with PostGIS running")
def test_place_crud_flow() -> None:
    with TestClient(app=create_app()) as client:
        created = client.post(
            "/places",
            json={"name": "Test City", "description": "A test place", "longitude": 10.0, "latitude": 60.0},
        )
        assert created.status_code == 201
        place = created.json()
        assert place["name"] == "Test City"
        assert place["longitude"] == 10.0
        assert place["latitude"] == 60.0

        listed = client.get("/places")
        assert listed.status_code == 200
        assert len(listed.json()) >= 1

        fetched = client.get(f"/places/{place['id']}")
        assert fetched.status_code == 200

        deleted = client.delete(f"/places/{place['id']}")
        assert deleted.status_code == 204

        missing = client.get(f"/places/{place['id']}")
        assert missing.status_code == 404