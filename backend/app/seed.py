"""Seed the database with demo farmers and products for local development."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .database import SessionLocal
from .models import Farmer, Product, User
from .security import hash_password

DEMO_PASSWORD = "farmer123"
DEMO_CONSUMER_PASSWORD = "consumer123"

FARMERS = [
    {
        "name": "Ramesh Gowda",
        "email": "ramesh@fmis.dev",
        "farm_name": "Green Valley Farm",
        "location": "Kundapura, Karnataka",
        "phone": "+91 98765 43210",
        "bio": "Third-generation farmer growing chemical-free vegetables for the local market.",
    },
    {
        "name": "Lakshmi Rao",
        "email": "lakshmi@fmis.dev",
        "farm_name": "Sunrise Organics",
        "location": "Udupi, Karnataka",
        "phone": "+91 91234 56789",
        "bio": "Small organic farm specialising in seasonal fruit and traditional rice varieties.",
    },
]

PRODUCTS = [
    {
        "name": "Fresh Tomatoes",
        "category": "Vegetables",
        "description": "Firm, vine-ripened tomatoes picked this morning.",
        "price": 40,
        "unit": "kg",
        "quantity_available": 120,
        "farmer_index": 0,
        "image_url": "https://images.unsplash.com/photo-1546094096-0df4bcaaa337?auto=format&fit=crop&w=600&q=80",
    },
    {
        "name": "Spinach",
        "category": "Vegetables",
        "description": "Tender green spinach bunches from the shade net.",
        "price": 25,
        "unit": "bunch",
        "quantity_available": 40,
        "farmer_index": 0,
        "image_url": "https://images.unsplash.com/photo-1576045057995-568f588f82fb?auto=format&fit=crop&w=600&q=80",
    },
    {
        "name": "Green Chillies",
        "category": "Vegetables",
        "description": "Fresh, medium-hot green chillies.",
        "price": 30,
        "unit": "kg",
        "quantity_available": 25,
        "farmer_index": 0,
        "image_url": "https://images.unsplash.com/photo-1583258292688-d0213dc5a3a8?auto=format&fit=crop&w=600&q=80",
    },
    {
        "name": "Fresh Mangoes",
        "category": "Fruits",
        "description": "Sweet seasonal mangoes, perfect for smoothies and desserts.",
        "price": 120,
        "unit": "kg",
        "quantity_available": 80,
        "farmer_index": 1,
        "image_url": "https://images.unsplash.com/photo-1553279768-865429fa0078?auto=format&fit=crop&w=600&q=80",
    },
    {
        "name": "Bananas",
        "category": "Fruits",
        "description": "Naturally ripened local bananas sold by the dozen.",
        "price": 45,
        "unit": "dozen",
        "quantity_available": 60,
        "farmer_index": 1,
        "image_url": "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?auto=format&fit=crop&w=600&q=80",
    },
    {
        "name": "Coconuts",
        "category": "Fruits",
        "description": "Fresh coconuts straight from the grove.",
        "price": 35,
        "unit": "piece",
        "quantity_available": 200,
        "farmer_index": 1,
        "image_url": "https://images.unsplash.com/photo-1580984969071-a8da5656c2fb?auto=format&fit=crop&w=600&q=80",
    },
    {
        "name": "Quality Rice",
        "category": "Grains",
        "description": "Locally milled rice with a soft, fluffy texture.",
        "price": 55,
        "unit": "kg",
        "quantity_available": 500,
        "farmer_index": 1,
        "image_url": "https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=600&q=80",
    },
    {
        "name": "Toor Dal",
        "category": "Pulses",
        "description": "Cleaned and sun-dried pigeon peas.",
        "price": 140,
        "unit": "kg",
        "quantity_available": 100,
        "farmer_index": 0,
        "image_url": "https://images.unsplash.com/photo-1599909533730-3d6c0e6a9b0f?auto=format&fit=crop&w=600&q=80",
    },
    {
        "name": "Fresh Milk",
        "category": "Dairy",
        "description": "Farm-fresh milk delivered chilled each morning.",
        "price": 60,
        "unit": "litre",
        "quantity_available": 30,
        "farmer_index": 0,
        "image_url": "https://images.unsplash.com/photo-1550583724-b2692b85b150?auto=format&fit=crop&w=600&q=80",
    },
]


def seed(db: Session) -> None:
    farmers: list[Farmer] = []

    for entry in FARMERS:
        user = User(
            name=entry["name"],
            email=entry["email"],
            password_hash=hash_password(DEMO_PASSWORD),
            role="farmer",
        )
        user.farmer = Farmer(
            farm_name=entry["farm_name"],
            location=entry["location"],
            phone=entry["phone"],
            bio=entry["bio"],
        )
        db.add(user)
        farmers.append(user.farmer)

    db.add(
        User(
            name="Asha Shetty",
            email="asha@fmis.dev",
            password_hash=hash_password(DEMO_CONSUMER_PASSWORD),
            role="consumer",
        )
    )

    db.flush()

    for entry in PRODUCTS:
        data = dict(entry)
        farmer_index = data.pop("farmer_index")
        db.add(Product(**data, farmer_id=farmers[farmer_index].id))

    db.commit()


def seed_if_empty() -> None:
    with SessionLocal() as db:
        user_count = db.scalar(select(func.count()).select_from(User))
        if user_count:
            return
        seed(db)


if __name__ == "__main__":
    seed_if_empty()
    print("Database seeded with demo data.")
    print("Farmer login:   ramesh@fmis.dev / farmer123")
    print("Consumer login: asha@fmis.dev / consumer123")
