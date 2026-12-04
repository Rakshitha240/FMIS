from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..deps import require_farmer
from ..models import Farmer, Product, User
from ..schemas import FarmerRead, ProductRead

router = APIRouter(prefix="/api/farmers", tags=["farmers"])


def _farmer_query():
    return select(Farmer).options(
        selectinload(Farmer.products).selectinload(Product.farmer)
    )


@router.get("", response_model=list[FarmerRead])
def list_farmers(db: Session = Depends(get_db)) -> list[Farmer]:
    return list(db.scalars(_farmer_query().order_by(Farmer.farm_name)).all())


@router.get("/me", response_model=FarmerRead)
def read_my_farm(
    user: User = Depends(require_farmer), db: Session = Depends(get_db)
) -> Farmer:
    farmer = db.scalar(_farmer_query().where(Farmer.user_id == user.id))
    if farmer is None:
        raise HTTPException(status_code=404, detail="Farmer profile not found")
    return farmer


@router.get("/me/products", response_model=list[ProductRead])
def list_my_products(
    user: User = Depends(require_farmer), db: Session = Depends(get_db)
) -> list[Product]:
    return list(
        db.scalars(
            select(Product)
            .options(selectinload(Product.farmer))
            .where(Product.farmer_id == user.farmer.id)
            .order_by(Product.created_at.desc())
        ).all()
    )


@router.get("/{farmer_id}", response_model=FarmerRead)
def read_farmer(farmer_id: int, db: Session = Depends(get_db)) -> Farmer:
    farmer = db.scalar(_farmer_query().where(Farmer.id == farmer_id))
    if farmer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Farmer not found"
        )
    return farmer
