"""Tests for product listing query validation and pagination bounds."""

import unittest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Farmer, Product, User
from app.routers.products import MAX_LIMIT, MAX_SKIP


class ProductListingQueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        cls.SessionLocal = sessionmaker(
            bind=cls.engine, autoflush=False, autocommit=False
        )
        Base.metadata.create_all(cls.engine)

        def override_get_db():
            db = cls.SessionLocal()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        cls.client = TestClient(app)

        with cls.SessionLocal() as db:
            user = User(
                name="Test Farmer",
                email="test.farmer@example.com",
                password_hash="not-used-in-tests",
                role="farmer",
            )
            user.farmer = Farmer(
                farm_name="Test Farm",
                location="Test Village",
                phone="0000000000",
                bio="",
            )
            db.add(user)
            db.flush()
            for index in range(3):
                db.add(
                    Product(
                        name=f"Test Product {index}",
                        category="Vegetables",
                        description="",
                        price=10 + index,
                        unit="kg",
                        quantity_available=5,
                        farmer_id=user.farmer.id,
                    )
                )
            db.commit()

    @classmethod
    def tearDownClass(cls):
        app.dependency_overrides.clear()
        Base.metadata.drop_all(cls.engine)
        cls.engine.dispose()

    def assert_invalid(self, query: str) -> None:
        response = self.client.get(f"/api/products?{query}")
        self.assertEqual(response.status_code, 422, response.text)

    def test_default_pagination_succeeds(self):
        response = self.client.get("/api/products")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 3)

    def test_skip_zero_is_allowed(self):
        response = self.client.get("/api/products?skip=0")

        self.assertEqual(response.status_code, 200)

    def test_negative_skip_is_rejected(self):
        self.assert_invalid("skip=-1")

    def test_skip_above_maximum_is_rejected(self):
        self.assert_invalid(f"skip={MAX_SKIP + 1}")

    def test_minimum_and_maximum_limit_are_allowed(self):
        minimum = self.client.get("/api/products?limit=1")
        maximum = self.client.get(f"/api/products?limit={MAX_LIMIT}")

        self.assertEqual(minimum.status_code, 200)
        self.assertEqual(len(minimum.json()), 1)
        self.assertEqual(maximum.status_code, 200)

    def test_zero_limit_is_rejected(self):
        self.assert_invalid("limit=0")

    def test_negative_limit_is_rejected(self):
        self.assert_invalid("limit=-1")

    def test_limit_above_maximum_is_rejected(self):
        self.assert_invalid(f"limit={MAX_LIMIT + 1}")

    def test_non_numeric_skip_is_rejected(self):
        self.assert_invalid("skip=not-a-number")

    def test_non_numeric_limit_is_rejected(self):
        self.assert_invalid("limit=not-a-number")

    def test_pagination_is_applied(self):
        first_page = self.client.get("/api/products?limit=2")
        second_page = self.client.get("/api/products?skip=2&limit=2")

        self.assertEqual(first_page.status_code, 200)
        self.assertEqual(second_page.status_code, 200)
        self.assertEqual(len(first_page.json()), 2)
        self.assertEqual(len(second_page.json()), 1)

    def test_invalid_farmer_id_is_rejected(self):
        self.assert_invalid("farmer_id=0")

    def test_oversized_search_is_rejected(self):
        self.assert_invalid("search=" + ("a" * 121))

    def test_oversized_category_is_rejected(self):
        self.assert_invalid("category=" + ("a" * 61))

    def test_blank_search_is_ignored(self):
        response = self.client.get("/api/products?search=%20%20%20")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 3)


if __name__ == "__main__":
    unittest.main()
