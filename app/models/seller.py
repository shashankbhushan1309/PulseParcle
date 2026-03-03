"""
Seller model — represents product suppliers in the B2B marketplace.

Extended attributes:
  - GST number for B2B compliance
  - Rating for trust scoring
  - KYC verification status
"""

from sqlalchemy import Column, Integer, String, Float, Boolean
from app.database import Base


class Seller(Base):
    __tablename__ = "sellers"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    phone = Column(String(15), unique=True, nullable=False)
    email = Column(String(100), nullable=True)
    gst_number = Column(String(20), nullable=True, comment="GST for B2B compliance")
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    address = Column(String(500), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    rating = Column(Float, default=4.0, comment="Avg seller rating (0-5)")
    is_verified = Column(Boolean, default=False, comment="KYC verification status")
    is_active = Column(Boolean, default=True)

    def __repr__(self):
        return f"<Seller(id={self.id}, name='{self.name}')>"
