"""
Pydantic schemas for Customer entity — request/response validation.
"""

from typing import Optional
from pydantic import BaseModel, Field


class LocationSchema(BaseModel):
    """Reusable lat/long location schema."""
    lat: float
    long: float


class CustomerBase(BaseModel):
    """Shared fields for customer creation and response."""
    name: str = Field(..., min_length=1, max_length=200, description="Kirana store name")
    phone: str = Field(..., min_length=10, max_length=15)
    email: Optional[str] = None
    gst_number: Optional[str] = None
    credit_balance: float = Field(default=0.0, ge=0)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None


class CustomerCreate(CustomerBase):
    """Schema for creating a new customer."""
    pass


class CustomerOut(CustomerBase):
    """Schema for customer API responses."""
    id: int
    is_active: bool = True

    class Config:
        from_attributes = True
