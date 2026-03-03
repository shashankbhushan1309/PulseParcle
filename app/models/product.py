"""
Product model — items sold by Sellers on the marketplace.

Extended attributes beyond the base spec:
  - Category for filtering (Grocery, FMCG, etc.)
  - Fragile flag → triggers surcharge during shipping
  - Min order quantity for B2B bulk ordering
  - Return policy flag
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    seller_id = Column(Integer, ForeignKey("sellers.id"), nullable=False)
    name = Column(String(200), nullable=False)
    selling_price = Column(Float, nullable=False, comment="Price in ₹")
    weight_kg = Column(Float, nullable=False, comment="Weight in kilograms")
    length_cm = Column(Float, default=0.0, comment="Length in centimeters")
    width_cm = Column(Float, default=0.0, comment="Width in centimeters")
    height_cm = Column(Float, default=0.0, comment="Height in centimeters")
    category = Column(String(100), nullable=True, comment="e.g. Grocery, FMCG, Stationery")
    is_fragile = Column(Boolean, default=False, comment="Fragile items get surcharge")
    min_order_qty = Column(Integer, default=1, comment="Minimum order quantity for B2B")
    is_returnable = Column(Boolean, default=True, comment="Return policy flag")
    is_active = Column(Boolean, default=True)

    # Relationship back to Seller
    seller = relationship("Seller", backref="products", lazy="joined")

    def __repr__(self):
        return f"<Product(id={self.id}, name='{self.name}', weight={self.weight_kg}kg)>"
