from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..deps import require_farmer
from ..models import Product, User
from ..schemas import ProductCreate, ProductRead, ProductUpdate

router = APIRouter(prefix="/api/products", tags=["products"])

DEFAULT_LIMIT = 100
MAX_LIMIT = 200
MAX_SKIP = 100_000
MAX_SEARCH_LENGTH = 120
MAX_CATEGORY_LENGTH = 60


@router.get("", response_model=list[ProductRead])
def list_products(
    search: Annotated[str | None, Query(max_length=MAX_SEARCH_LENGTH)] = None,
    category: Annotated[str | None, Query(max_length=MAX_CATEGORY_LENGTH)] = None,
    farmer_id: Annotated[int | None, Query(ge=1)] = None,
    skip: Annotated[int, Query(ge=0, le=MAX_SKIP)] = 0,
    limit: Annotated[int, Query(ge=1, le=MAX_LIMIT)] = DEFAULT_LIMIT,
    db: Session = Depends(get_db),
) -> list[Product]:
    query = select(Product).options(selectinload(Product.farmer))

    if search:
        search_term = search.strip()
        if search_term:
            term = f"%{search_term}%"
            query = query.where(
                or_(
                    Product.name.ilike(term),
                    Product.category.ilike(term),
                    Product.description.ilike(term),
                )
            )
    if category:
        category_value = category.strip()
        if category_value:
            query = query.where(Product.category == category_value)
    if farmer_id is not None:
        query = query.where(Product.farmer_id == farmer_id)

    query = (
        query.order_by(Product.created_at.desc(), Product.id.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(db.scalars(query).all())


@router.get("/categories", response_model=list[str])
def list_categories(db: Session = Depends(get_db)) -> list[str]:
    return list(
        db.scalars(select(Product.category).distinct().order_by(Product.category)).all()
    )


@router.get("/{product_id}", response_model=ProductRead)
def read_product(product_id: int, db: Session = Depends(get_db)) -> Product:
    product = db.scalar(
        select(Product)
        .options(selectinload(Product.farmer))
        .where(Product.id == product_id)
    )
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )
    return product


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate,
    user: User = Depends(require_farmer),
    db: Session = Depends(get_db),
) -> Product:
    product = Product(**payload.model_dump(), farmer_id=user.farmer.id)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def _get_owned_product(product_id: int, user: User, db: Session) -> Product:
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )
    if product.farmer_id != user.farmer.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only modify your own products",
        )
    return product


@router.patch("/{product_id}", response_model=ProductRead)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    user: User = Depends(require_farmer),
    db: Session = Depends(get_db),
) -> Product:
    product = _get_owned_product(product_id, user, db)
    for field, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    user: User = Depends(require_farmer),
    db: Session = Depends(get_db),
) -> Response:
    product = _get_owned_product(product_id, user, db)
    db.delete(product)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
