"""
Pydantic schemas for Seller entity — request/response validation.
"""

from typing import Optional
from pydantic import BaseModel, Field


class SellerBase(BaseModel):
    """Shared fields for seller creation and response."""
    name: str = Field(..., min_length=1, max_length=200)
    phone: str = Field(..., min_length=10, max_length=15)
    email: Optional[str] = None
    gst_number: Optional[str] = None
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    rating: float = Field(default=4.0, ge=0, le=5)
    is_verified: bool = False


class SellerCreate(SellerBase):
    """Schema for creating a new seller."""
    pass


class SellerOut(SellerBase):
    """Schema for seller API responses."""
    id: int
    is_active: bool = True

    class Config:
        from_attributes = True
