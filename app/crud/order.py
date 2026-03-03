"""
CRUD operations for Order entity.

Handles order creation, retrieval, listing, and status updates.
"""

from sqlalchemy.orm import Session
from app.models.order import Order


def create_order(db: Session, order_data: dict) -> Order:
    """Create and persist a new order."""
    db_order = Order(**order_data)
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return db_order


def get_order_by_id(db: Session, order_id: int) -> Order | None:
    """Fetch a single order by ID."""
    return db.query(Order).filter(Order.id == order_id).first()


def get_order_by_number(db: Session, order_number: str) -> Order | None:
    """Fetch a single order by its human-readable order number."""
    return db.query(Order).filter(Order.order_number == order_number).first()


def get_orders_by_customer(db: Session, customer_id: int, skip: int = 0, limit: int = 50) -> list[Order]:
    """Return all orders for a given customer, newest first."""
    return (
        db.query(Order)
        .filter(Order.customer_id == customer_id)
        .order_by(Order.created_at.desc())
        .offset(skip).limit(limit).all()
    )


def get_all_orders(db: Session, skip: int = 0, limit: int = 100) -> list[Order]:
    """Return all orders, newest first."""
    return db.query(Order).order_by(Order.created_at.desc()).offset(skip).limit(limit).all()


def update_order_status(db: Session, order_id: int, new_status: str) -> Order | None:
    """Update the status of an existing order."""
    order = get_order_by_id(db, order_id)
    if order:
        order.status = new_status
        db.commit()
        db.refresh(order)
    return order


def get_order_count(db: Session) -> int:
    """Total count of orders."""
    return db.query(Order).count()


def get_total_revenue(db: Session) -> float:
    """Sum of all order total amounts."""
    from sqlalchemy import func
    result = db.query(func.sum(Order.total_amount)).scalar()
    return result or 0.0
