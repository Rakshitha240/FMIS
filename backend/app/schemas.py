from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class FarmerSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    farm_name: str
    location: str
    phone: str
    bio: str = ""


class ProductBase(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    category: str = Field(min_length=1, max_length=60)
    description: str = ""
    price: float = Field(ge=0)
    unit: str = Field(default="kg", min_length=1, max_length=30)
    quantity_available: float = Field(default=0, ge=0)
    image_url: str = ""


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    category: str | None = Field(default=None, min_length=1, max_length=60)
    description: str | None = None
    price: float | None = Field(default=None, ge=0)
    unit: str | None = Field(default=None, min_length=1, max_length=30)
    quantity_available: float | None = Field(default=None, ge=0)
    image_url: str | None = None


class ProductRead(ProductBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    farmer_id: int
    created_at: datetime
    farmer: FarmerSummary


class FarmerRead(FarmerSummary):
    user_id: int
    created_at: datetime
    products: list[ProductRead] = []


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    role: str
    farmer: FarmerSummary | None = None


class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    role: Literal["consumer", "farmer"] = "consumer"
    farm_name: str | None = Field(default=None, max_length=150)
    location: str | None = Field(default=None, max_length=150)
    phone: str | None = Field(default=None, max_length=40)
    bio: str = ""


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead
