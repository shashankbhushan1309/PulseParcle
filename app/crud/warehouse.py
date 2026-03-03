"""
CRUD operations for Warehouse entity.
"""

from sqlalchemy.orm import Session
from app.models.warehouse import Warehouse
from app.schemas.warehouse import WarehouseCreate


def get_warehouse_by_id(db: Session, warehouse_id: int) -> Warehouse | None:
    """Fetch a single warehouse by primary key."""
    return db.query(Warehouse).filter(
        Warehouse.id == warehouse_id, Warehouse.is_active == True
    ).first()


def get_all_warehouses(db: Session) -> list[Warehouse]:
    """Return all active warehouses."""
    return db.query(Warehouse).filter(Warehouse.is_active == True).all()


def create_warehouse(db: Session, warehouse: WarehouseCreate) -> Warehouse:
    """Create and persist a new Warehouse record."""
    db_warehouse = Warehouse(**warehouse.model_dump())
    db.add(db_warehouse)
    db.commit()
    db.refresh(db_warehouse)
    return db_warehouse
