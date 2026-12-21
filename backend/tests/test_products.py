"""Product browsing, filtering, pagination bounds, CRUD, and ownership tests."""

import pytest

from app.routers.products import MAX_LIMIT, MAX_SKIP

from .utils import csrf_headers, register_user


def _farmer_client(client_factory, email="farmer@example.com"):
    client = client_factory()
    user = register_user(client, email=email, role="farmer")
    return client, user


def test_product_list_and_categories_are_public(client):
    assert client.get("/api/products").json() == []
    assert client.get("/api/products/categories").json() == []


def test_farmer_can_create_and_read_a_product(client):
    farmer = register_user(client, email="farmer@example.com", role="farmer")

    response = client.post(
        "/api/products",
        headers=csrf_headers(client),
        json={
            "name": "Fresh Tomatoes",
            "category": "Vegetables",
            "description": "Picked this morning.",
            "price": 40,
            "unit": "kg",
            "quantity_available": 25,
            "image_url": "https://example.com/tomatoes.jpg",
        },
    )

    assert response.status_code == 201, response.text
    product = response.json()
    assert product["name"] == "Fresh Tomatoes"
    assert product["price"] == 40
    assert product["farmer_id"] == farmer["farmer"]["id"]
    assert product["farmer"]["farm_name"] == "Test Farm"

    detail = client.get(f"/api/products/{product['id']}")
    assert detail.status_code == 200
    assert detail.json()["id"] == product["id"]

    listing = client.get("/api/products")
    assert [item["id"] for item in listing.json()] == [product["id"]]

    assert client.get("/api/products/categories").json() == ["Vegetables"]


def test_create_product_requires_farmer_account(client):
    register_user(client, email="consumer@example.com", role="consumer")

    response = client.post(
        "/api/products",
        headers=csrf_headers(client),
        json={
            "name": "Not Allowed",
            "category": "Vegetables",
            "price": 10,
            "unit": "kg",
            "quantity_available": 1,
        },
    )

    assert response.status_code == 403
    assert "farmer account" in response.json()["detail"]


def test_create_product_requires_authentication(client):
    response = client.post(
        "/api/products",
        json={
            "name": "Anonymous",
            "category": "Vegetables",
            "price": 10,
            "unit": "kg",
            "quantity_available": 1,
        },
    )

    assert response.status_code == 401


def test_create_product_validates_payload(client):
    register_user(client, email="farmer@example.com", role="farmer")

    negative_price = client.post(
        "/api/products",
        headers=csrf_headers(client),
        json={
            "name": "Cheap",
            "category": "Vegetables",
            "price": -1,
            "unit": "kg",
            "quantity_available": 1,
        },
    )
    assert negative_price.status_code == 422

    missing_name = client.post(
        "/api/products",
        headers=csrf_headers(client),
        json={"category": "Vegetables", "price": 1},
    )
    assert missing_name.status_code == 422


def test_product_search_and_filters(client_factory):
    farmer_one, _ = _farmer_client(client_factory, "farmer1@example.com")
    farmer_two = client_factory()
    farmer_two_user = register_user(
        farmer_two, email="farmer2@example.com", role="farmer", farm_name="Second Farm"
    )

    tomatoes = then_create(
        farmer_one,
        name="Fresh Tomatoes",
        category="Vegetables",
        description="Vine ripened tomatoes.",
    )
    rice = then_create(
        farmer_one,
        name="Basmati Rice",
        category="Grains",
        description="Soft and fluffy rice.",
    )
    mangoes = then_create(
        farmer_two,
        name="Alphonso Mangoes",
        category="Fruits",
        description="Sweet seasonal mangoes.",
    )

    assert {item["id"] for item in farmer_one.get("/api/products?search=tomato").json()} == {
        tomatoes["id"]
    }
    assert {
        item["id"]
        for item in farmer_one.get("/api/products?search=SEASONAL").json()
    } == {mangoes["id"]}
    assert {
        item["id"]
        for item in farmer_one.get("/api/products?category=Grains").json()
    } == {rice["id"]}
    assert {
        item["id"]
        for item in farmer_one.get(
            f"/api/products?farmer_id={farmer_two_user['farmer']['id']}"
        ).json()
    } == {mangoes["id"]}

    assert farmer_one.get("/api/products/categories").json() == [
        "Fruits",
        "Grains",
        "Vegetables",
    ]


def then_create(client, **overrides):
    """Create a product, allowing tests to tweak the default fields."""
    payload = {
        "name": "Product",
        "category": "Vegetables",
        "description": "",
        "price": 20,
        "unit": "kg",
        "quantity_available": 5,
        **overrides,
    }
    # farmer_id is not accepted by the create schema; drop test-only hints.
    payload.pop("farmer_id", None)
    response = client.post(
        "/api/products",
        headers=csrf_headers(client),
        json=payload,
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_product_pagination(client):
    register_user(client, email="farmer@example.com", role="farmer")

    for index in range(5):
        then_create(client, name=f"Product {index}")

    assert len(client.get("/api/products?limit=2").json()) == 2
    assert len(client.get("/api/products?skip=4&limit=10").json()) == 1


def test_missing_product_returns_404(client):
    response = client.get("/api/products/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"


def test_farmer_can_update_own_product(client):
    register_user(client, email="farmer@example.com", role="farmer")
    product = then_create(client, name="Old Name", price=40)

    response = client.patch(
        f"/api/products/{product['id']}",
        headers=csrf_headers(client),
        json={"name": "New Name", "price": 55},
    )

    assert response.status_code == 200, response.text
    updated = response.json()
    assert updated["name"] == "New Name"
    assert updated["price"] == 55
    assert updated["category"] == product["category"]


def test_farmer_cannot_update_another_farmers_product(client_factory):
    owner, _ = _farmer_client(client_factory, "owner@example.com")
    product = then_create(owner, name="Owner Product")

    other, _ = _farmer_client(client_factory, "other@example.com")
    response = other.patch(
        f"/api/products/{product['id']}",
        headers=csrf_headers(other),
        json={"name": "Stolen"},
    )

    assert response.status_code == 403
    assert "only modify your own products" in response.json()["detail"]


def test_update_missing_product_returns_404(client):
    register_user(client, email="farmer@example.com", role="farmer")

    response = client.patch(
        "/api/products/9999",
        headers=csrf_headers(client),
        json={"name": "Nope"},
    )

    assert response.status_code == 404


def test_farmer_can_delete_own_product(client):
    register_user(client, email="farmer@example.com", role="farmer")
    product = then_create(client, name="Temporary")

    response = client.delete(
        f"/api/products/{product['id']}",
        headers=csrf_headers(client),
    )

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/api/products/{product['id']}").status_code == 404


def test_farmer_cannot_delete_another_farmers_product(client_factory):
    owner, _ = _farmer_client(client_factory, "owner@example.com")
    product = then_create(owner, name="Owner Product")

    other, _ = _farmer_client(client_factory, "other@example.com")
    response = other.delete(
        f"/api/products/{product['id']}",
        headers=csrf_headers(other),
    )

    assert response.status_code == 403
    assert owner.get(f"/api/products/{product['id']}").status_code == 200


@pytest.mark.parametrize(
    "query",
    [
        "skip=-1",
        f"skip={MAX_SKIP + 1}",
        "limit=0",
        "limit=-1",
        f"limit={MAX_LIMIT + 1}",
        "skip=not-a-number",
        "limit=not-a-number",
        "farmer_id=0",
        "search=" + ("a" * 121),
        "category=" + ("a" * 61),
    ],
)
def test_product_listing_rejects_invalid_query_values(client, query):
    response = client.get(f"/api/products?{query}")

    assert response.status_code == 422, response.text


def test_product_listing_allows_pagination_boundaries(client):
    register_user(client, email="farmer@example.com", role="farmer")
    for index in range(3):
        then_create(client, name=f"Product {index}")

    assert client.get("/api/products?skip=0").status_code == 200

    minimum = client.get("/api/products?limit=1")
    maximum = client.get(f"/api/products?limit={MAX_LIMIT}")

    assert minimum.status_code == 200
    assert len(minimum.json()) == 1
    assert maximum.status_code == 200


def test_product_listing_ignores_blank_search(client):
    register_user(client, email="farmer@example.com", role="farmer")
    then_create(client, name="Only Product")

    response = client.get("/api/products?search=%20%20%20")

    assert response.status_code == 200
    assert len(response.json()) == 1
