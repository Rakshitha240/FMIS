"""Farmer directory, farm profile, and listing tests."""

from .utils import csrf_headers, register_user


def test_farmer_directory_is_public_and_includes_products(client_factory):
    farmer_client = client_factory()
    farmer = register_user(
        farmer_client,
        email="farmer@example.com",
        role="farmer",
        farm_name="Green Valley Farm",
        location="Kundapura",
    )
    product = farmer_client.post(
        "/api/products",
        headers=csrf_headers(farmer_client),
        json={
            "name": "Tomatoes",
            "category": "Vegetables",
            "price": 40,
            "unit": "kg",
            "quantity_available": 12,
        },
    ).json()

    public_client = client_factory()
    response = public_client.get("/api/farmers")

    assert response.status_code == 200
    farms = response.json()
    assert len(farms) == 1
    assert farms[0]["id"] == farmer["farmer"]["id"]
    assert farms[0]["farm_name"] == "Green Valley Farm"
    assert farms[0]["location"] == "Kundapura"
    assert [item["id"] for item in farms[0]["products"]] == [product["id"]]


def test_farmer_detail_returns_404_for_unknown_farm(client):
    response = client.get("/api/farmers/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Farmer not found"


def test_farmer_can_read_own_farm_and_products(client):
    farmer = register_user(client, email="farmer@example.com", role="farmer")
    created = client.post(
        "/api/products",
        headers=csrf_headers(client),
        json={
            "name": "Mangoes",
            "category": "Fruits",
            "price": 120,
            "unit": "kg",
            "quantity_available": 8,
        },
    ).json()

    farm = client.get("/api/farmers/me")
    assert farm.status_code == 200
    assert farm.json()["id"] == farmer["farmer"]["id"]

    products = client.get("/api/farmers/me/products")
    assert products.status_code == 200
    assert [item["id"] for item in products.json()] == [created["id"]]


def test_consumer_cannot_access_farmer_only_endpoints(client):
    register_user(client, email="consumer@example.com", role="consumer")

    for path in ("/api/farmers/me", "/api/farmers/me/products"):
        response = client.get(path)
        assert response.status_code == 403
        assert "farmer account" in response.json()["detail"]


def test_farmer_only_endpoints_require_authentication(client):
    for path in ("/api/farmers/me", "/api/farmers/me/products"):
        assert client.get(path).status_code == 401


def test_farmer_directory_is_sorted_by_farm_name(client_factory):
    for email, farm_name in (
        ("z@example.com", "Zucchini Farm"),
        ("a@example.com", "Almond Farm"),
        ("m@example.com", "Mango Farm"),
    ):
        farmer_client = client_factory()
        register_user(
            farmer_client,
            email=email,
            role="farmer",
            farm_name=farm_name,
        )

    public_client = client_factory()
    names = [farm["farm_name"] for farm in public_client.get("/api/farmers").json()]

    assert names == ["Almond Farm", "Mango Farm", "Zucchini Farm"]
