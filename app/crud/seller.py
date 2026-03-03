"""
CRUD operations for Seller entity.
"""

from sqlalchemy.orm import Session
from app.models.seller import Seller
from app.schemas.seller import SellerCreate


def get_seller_by_id(db: Session, seller_id: int) -> Seller | None:
    """Fetch a single seller by primary key."""
    return db.query(Seller).filter(Seller.id == seller_id, Seller.is_active == True).first()


def get_all_sellers(db: Session, skip: int = 0, limit: int = 100) -> list[Seller]:
    """Return a paginated list of active sellers."""
    return db.query(Seller).filter(Seller.is_active == True).offset(skip).limit(limit).all()


def create_seller(db: Session, seller: SellerCreate) -> Seller:
    """Create and persist a new Seller record."""
    db_seller = Seller(**seller.model_dump())
    db.add(db_seller)
    db.commit()
    db.refresh(db_seller)
    return db_seller
