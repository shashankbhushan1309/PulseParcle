"""
CRUD operations for Customer entity.
"""

from sqlalchemy.orm import Session
from app.models.customer import Customer
from app.schemas.customer import CustomerCreate


def get_customer_by_id(db: Session, customer_id: int) -> Customer | None:
    """Fetch a single customer by primary key."""
    return db.query(Customer).filter(Customer.id == customer_id, Customer.is_active == True).first()


def get_all_customers(db: Session, skip: int = 0, limit: int = 100) -> list[Customer]:
    """Return a paginated list of active customers."""
    return db.query(Customer).filter(Customer.is_active == True).offset(skip).limit(limit).all()


def create_customer(db: Session, customer: CustomerCreate) -> Customer:
    """Create and persist a new Customer record."""
    db_customer = Customer(**customer.model_dump())
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer
