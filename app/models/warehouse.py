"""
Warehouse model — marketplace fulfilment centres across India.

Extended attributes:
  - Capacity tracking (max and current load)
  - City/state for zone-based filtering
  - Active flag for maintenance windows
"""

from sqlalchemy import Column, Integer, String, Float, Boolean
from app.database import Base


class Warehouse(Base):
    __tablename__ = "warehouses"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(200), nullable=False, comment="e.g. BLR_Warehouse")
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    max_capacity_kg = Column(Float, default=100000.0, comment="Max storage in kg")
    current_load_kg = Column(Float, default=0.0, comment="Current stored weight in kg")
    is_active = Column(Boolean, default=True)

    def __repr__(self):
        return f"<Warehouse(id={self.id}, name='{self.name}')>"
