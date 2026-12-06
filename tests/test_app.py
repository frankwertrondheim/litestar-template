from litestar.testing import TestClient

from litestar_template.app import create_app


def test_health_check() -> None:
    with TestClient(app=create_app()) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


def test_ready_check() -> None:
    with TestClient(app=create_app()) as client:
        response = client.get("/ready")
        assert response.status_code == 200
        assert response.json() == {"status": "ready"}


def test_place_crud_flow(client: TestClient) -> None:
    created = client.post(
        "/places",
        json={
            "name": "Test City",
            "description": "A test place",
            "longitude": 10.0,
            "latitude": 60.0,
        },
    )
    assert created.status_code == 201
    place = created.json()
    assert place["name"] == "Test City"
    assert place["longitude"] == 10.0
    assert place["latitude"] == 60.0

    listed = client.get("/places")
    assert listed.status_code == 200
    assert any(p["id"] == place["id"] for p in listed.json())

    fetched = client.get(f"/places/{place['id']}")
    assert fetched.status_code == 200

    deleted = client.delete(f"/places/{place['id']}")
    assert deleted.status_code == 204

    missing = client.get(f"/places/{place['id']}")
    assert missing.status_code == 404


def test_nearby_places(client: TestClient) -> None:
    # Create a place at the Oslo center, then search around it
    created = client.post(
        "/places",
        json={"name": "Nearby Test", "description": "", "longitude": 10.75, "latitude": 59.91},
    )
    assert created.status_code == 201

    response = client.get(
        "/places/nearby", params={"longitude": 10.75, "latitude": 59.91, "radius_km": 100}
    )
    assert response.status_code == 200
    results = response.json()
    assert any(p["name"] == "Nearby Test" for p in results)
    # Results are sorted by distance and include distance_km
    distances = [p["distance_km"] for p in results]
    assert distances == sorted(distances)

    # Invalid coordinates are rejected
    bad = client.get("/places/nearby", params={"longitude": 200, "latitude": 59.91})
    assert 400 <= bad.status_code < 500
