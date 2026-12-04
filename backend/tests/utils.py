"""Small helpers shared by the backend API tests."""

from fastapi.testclient import TestClient

DEFAULT_PASSWORD = "secret123"

PRODUCT_PAYLOAD = {
    "name": "Fresh Tomatoes",
    "category": "Vegetables",
    "description": "Vine-ripened tomatoes picked this morning.",
    "price": 40.0,
    "unit": "kg",
    "quantity_available": 25.0,
    "image_url": "",
}


def csrf_headers(client: TestClient) -> dict[str, str]:
    """Build the double-submit CSRF header from the client's cookie jar."""
    token = client.cookies.get("fmis_csrf")
    return {"X-CSRF-Token": token} if token else {}


def register_user(
    client: TestClient,
    email: str = "user@example.com",
    role: str = "consumer",
    password: str = DEFAULT_PASSWORD,
    name: str = "Test User",
    **overrides,
) -> dict:
    """Register a user through the API and return the user payload."""
    payload = {
        "name": name,
        "email": email,
        "password": password,
        "role": role,
    }
    if role == "farmer":
        payload.update(
            {
                "farm_name": "Test Farm",
                "location": "Test Town",
                "phone": "+91 90000 00000",
                "bio": "A test farm.",
            }
        )
    payload.update(overrides)

    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 201, response.text
    return response.json()["user"]


def login(
    client: TestClient,
    email: str,
    password: str = DEFAULT_PASSWORD,
    expected_status: int = 200,
) -> dict:
    """Log a client in and return the user payload."""
    response = client.post(
        "/api/auth/login",
        data={"username": email, "password": password},
    )
    assert response.status_code == expected_status, response.text
    return response.json()["user"] if expected_status == 200 else response.json()


def create_product(client: TestClient, **overrides) -> dict:
    """Create a product as the currently authenticated farmer."""
    payload = {**PRODUCT_PAYLOAD, **overrides}
    response = client.post(
        "/api/products",
        json=payload,
        headers=csrf_headers(client),
    )
    assert response.status_code == 201, response.text
    return response.json()
