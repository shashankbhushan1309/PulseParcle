"""
CRUD operations for Product entity.
"""

from sqlalchemy.orm import Session
from app.models.product import Product
from app.schemas.product import ProductCreate


def get_product_by_id(db: Session, product_id: int) -> Product | None:
    """Fetch a single product by primary key."""
    return db.query(Product).filter(Product.id == product_id, Product.is_active == True).first()


def get_products_by_seller(db: Session, seller_id: int) -> list[Product]:
    """Return all active products for a given seller."""
    return db.query(Product).filter(
        Product.seller_id == seller_id, Product.is_active == True
    ).all()


def get_all_products(db: Session, skip: int = 0, limit: int = 100) -> list[Product]:
    """Return a paginated list of active products."""
    return db.query(Product).filter(Product.is_active == True).offset(skip).limit(limit).all()


def create_product(db: Session, product: ProductCreate) -> Product:
    """Create and persist a new Product record."""
    db_product = Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product
