"""
Order model — represents a B2B order placed by a Kirana store.

A Kirana owner's core workflow:
  1. Browse products from sellers
  2. Place an order (with quantity, delivery speed)
  3. System finds the nearest warehouse & calculates shipping
  4. Track the order through its lifecycle

Extended attributes for real-world B2B:
  - Order status lifecycle (placed → confirmed → shipped → delivered)
  - GST invoice number for B2B compliance
  - Payment status tracking
  - Estimated delivery date
  - Delivery notes for the rider
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_number = Column(String(30), unique=True, nullable=False, comment="Human-readable order ID e.g. PP-2026-00001")

    # ── Who & What ──
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    seller_id = Column(Integer, ForeignKey("sellers.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)

    # ── Pricing ──
    product_price = Column(Float, nullable=False, comment="Unit price at time of order (₹)")
    total_product_cost = Column(Float, nullable=False, comment="quantity × unit price")
    shipping_charge = Column(Float, nullable=False, comment="Calculated shipping cost")
    total_amount = Column(Float, nullable=False, comment="Product cost + shipping charge")

    # ── Shipping Details ──
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False)
    delivery_speed = Column(String(20), nullable=False, comment="standard / express")
    transport_mode = Column(String(30), nullable=True, comment="MiniVan / Truck / Aeroplane")
    distance_km = Column(Float, nullable=True)

    # ── Status & Lifecycle ──
    status = Column(String(30), default="placed", nullable=False,
                    comment="placed → confirmed → shipped → out_for_delivery → delivered → cancelled")
    payment_status = Column(String(20), default="pending", comment="pending / paid / cod / credit")

    # ── B2B / GST ──
    gst_invoice_number = Column(String(30), nullable=True, comment="Auto-generated GST invoice")

    # ── Delivery ──
    delivery_notes = Column(Text, nullable=True, comment="Special instructions for rider")
    estimated_delivery_date = Column(DateTime, nullable=True)

    # ── Timestamps ──
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # ── Relationships ──
    customer = relationship("Customer", backref="orders", lazy="joined")
    seller = relationship("Seller", backref="orders", lazy="joined")
    product = relationship("Product", backref="orders", lazy="joined")
    warehouse = relationship("Warehouse", backref="orders", lazy="joined")

    def __repr__(self):
        return f"<Order(id={self.id}, order_number='{self.order_number}', status='{self.status}')>"
