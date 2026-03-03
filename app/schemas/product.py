"""
Pydantic schemas for Product entity — request/response validation.
"""

from typing import Optional
from pydantic import BaseModel, Field


class ProductBase(BaseModel):
    """Shared fields for product creation and response."""
    seller_id: int
    name: str = Field(..., min_length=1, max_length=200)
    selling_price: float = Field(..., gt=0, description="Price in ₹")
    weight_kg: float = Field(..., gt=0, description="Weight in kilograms")
    length_cm: float = Field(default=0.0, ge=0)
    width_cm: float = Field(default=0.0, ge=0)
    height_cm: float = Field(default=0.0, ge=0)
    category: Optional[str] = None
    is_fragile: bool = False
    min_order_qty: int = Field(default=1, ge=1, description="Minimum order quantity")
    is_returnable: bool = True


class ProductCreate(ProductBase):
    """Schema for creating a new product."""
    pass


class ProductOut(ProductBase):
    """Schema for product API responses."""
    id: int
    is_active: bool = True

    class Config:
        from_attributes = True
