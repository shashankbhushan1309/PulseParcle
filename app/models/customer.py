"""
Customer model — represents Kirana stores ordering on the platform.

Extended attributes beyond the base spec:
  - GST number for B2B invoicing
  - Credit balance for store ledger
  - Full address fields for logistics
  - Soft-delete via is_active flag
"""

from sqlalchemy import Column, Integer, String, Float, Boolean
from app.database import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(200), nullable=False, comment="Kirana store name")
    phone = Column(String(15), unique=True, nullable=False)
    email = Column(String(100), nullable=True)
    gst_number = Column(String(20), nullable=True, comment="GST for B2B invoices")
    credit_balance = Column(Float, default=0.0, comment="Store credit ledger (₹)")
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    address = Column(String(500), nullable=True, comment="Full text address")
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    pincode = Column(String(10), nullable=True)
    is_active = Column(Boolean, default=True)

    def __repr__(self):
        return f"<Customer(id={self.id}, name='{self.name}')>"
