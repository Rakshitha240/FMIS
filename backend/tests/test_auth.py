"""Authentication, session-cookie, CSRF, and authorization tests."""

from app.security import create_access_token

from .utils import (
    DEFAULT_PASSWORD,
    csrf_headers,
    login,
    register_user,
)


def _set_cookie_headers(response) -> list[str]:
    return response.headers.get_list("set-cookie")


def test_register_consumer_sets_session_and_csrf_cookies(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Asha Shetty",
            "email": "Asha@Example.com",
            "password": DEFAULT_PASSWORD,
            "role": "consumer",
        },
    )

    assert response.status_code == 201, response.text
    body = response.json()
    assert body["user"]["email"] == "asha@example.com"
    assert body["user"]["role"] == "consumer"
    assert "access_token" not in body

    cookies = _set_cookie_headers(response)
    session_cookie = next(c for c in cookies if c.startswith("fmis_session="))
    csrf_cookie = next(c for c in cookies if c.startswith("fmis_csrf="))
    assert "HttpOnly" in session_cookie
    assert "HttpOnly" not in csrf_cookie
    assert "SameSite=lax" in session_cookie

    assert client.get("/api/auth/me").status_code == 200


def test_register_farmer_creates_farm_profile(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Ramesh Gowda",
            "email": "ramesh@example.com",
            "password": DEFAULT_PASSWORD,
            "role": "farmer",
            "farm_name": "Green Valley Farm",
            "location": "Kundapura",
            "phone": "+91 98765 43210",
            "bio": "Chemical-free vegetables.",
        },
    )

    assert response.status_code == 201, response.text
    farmer = response.json()["user"]["farmer"]
    assert farmer == {
        "id": farmer["id"],
        "farm_name": "Green Valley Farm",
        "location": "Kundapura",
        "phone": "+91 98765 43210",
        "bio": "Chemical-free vegetables.",
    }


def test_register_farmer_requires_farm_details(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Incomplete Farmer",
            "email": "incomplete@example.com",
            "password": DEFAULT_PASSWORD,
            "role": "farmer",
        },
    )

    assert response.status_code == 422
    detail = response.json()["detail"]
    assert "farm_name" in detail
    assert "location" in detail
    assert "phone" in detail


def test_register_rejects_duplicate_email_case_insensitively(client):
    register_user(client, email="Farmer@Example.com", role="farmer", farm_name="A Farm")

    response = client.post(
        "/api/auth/register",
        json={
            "name": "Another Farmer",
            "email": "farmer@example.com",
            "password": DEFAULT_PASSWORD,
            "role": "farmer",
            "farm_name": "B Farm",
            "location": "Elsewhere",
            "phone": "123",
        },
    )

    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


def test_register_rejects_invalid_email_and_short_password(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Bad Input",
            "email": "not-an-email",
            "password": "short",
            "role": "consumer",
        },
    )

    assert response.status_code == 422


def test_login_returns_user_and_session_cookies(client):
    register_user(client, email="asha@example.com")
    client.cookies.clear()

    response = client.post(
        "/api/auth/login",
        data={"username": "ASHA@example.com", "password": DEFAULT_PASSWORD},
    )

    assert response.status_code == 200, response.text
    assert response.json()["user"]["email"] == "asha@example.com"
    assert "access_token" not in response.json()
    assert client.cookies.get("fmis_session")
    assert client.cookies.get("fmis_csrf")
    assert client.get("/api/auth/me").status_code == 200


def test_login_rejects_wrong_password(client):
    register_user(client, email="asha@example.com")
    client.cookies.clear()

    response = client.post(
        "/api/auth/login",
        data={"username": "asha@example.com", "password": "wrong-password"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_me_requires_authentication(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


def test_me_rejects_invalid_bearer_token(client):
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer not-a-real-token"},
    )

    assert response.status_code == 401


def test_logout_clears_the_session(client):
    register_user(client, email="asha@example.com")
    assert client.get("/api/auth/me").status_code == 200

    response = client.post("/api/auth/logout", headers=csrf_headers(client))

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert client.get("/api/auth/me").status_code == 401


def test_unsafe_cookie_requests_require_matching_csrf_token(client):
    register_user(
        client,
        email="farmer@example.com",
        role="farmer",
    )
    product = {
        "name": "Tomatoes",
        "category": "Vegetables",
        "price": 40,
        "unit": "kg",
        "quantity_available": 10,
    }

    missing = client.post("/api/products", json=product)
    assert missing.status_code == 403
    assert missing.json()["detail"] == "CSRF token missing or invalid"

    wrong = client.post(
        "/api/products",
        json=product,
        headers={"X-CSRF-Token": "definitely-not-the-cookie-value"},
    )
    assert wrong.status_code == 403

    allowed = client.post(
        "/api/products",
        json=product,
        headers=csrf_headers(client),
    )
    assert allowed.status_code == 201, allowed.text


def test_safe_requests_do_not_require_csrf_token(client):
    register_user(client, email="farmer@example.com", role="farmer")

    assert client.get("/api/products").status_code == 200
    assert client.get("/api/auth/me").status_code == 200


def test_bearer_token_is_still_accepted_for_compatibility(client_factory):
    farmer_client = client_factory()
    farmer = register_user(
        farmer_client,
        email="farmer@example.com",
        role="farmer",
    )
    token = create_access_token(farmer["id"])

    api_client = client_factory()
    headers = {"Authorization": f"Bearer {token}"}

    me = api_client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "farmer@example.com"

    # Bearer-auth requests are not cookie-authenticated, so no CSRF header is
    # needed even for unsafe methods.
    created = api_client.post(
        "/api/products",
        headers=headers,
        json={
            "name": "Bearer Product",
            "category": "Vegetables",
            "price": 10,
            "unit": "kg",
            "quantity_available": 1,
        },
    )
    assert created.status_code == 201, created.text
