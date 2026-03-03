"""
Pydantic schemas for Warehouse entity — request/response validation.
"""

from typing import Optional
from pydantic import BaseModel, Field


class WarehouseLocationSchema(BaseModel):
    """Location sub-schema used in API responses."""
    lat: float
    long: float


class WarehouseBase(BaseModel):
    """Shared fields for warehouse creation and response."""
    name: str = Field(..., min_length=1, max_length=200)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    city: Optional[str] = None
    state: Optional[str] = None
    max_capacity_kg: float = Field(default=100000.0, gt=0)
    current_load_kg: float = Field(default=0.0, ge=0)


class WarehouseCreate(WarehouseBase):
    """Schema for creating a new warehouse."""
    pass


class WarehouseOut(WarehouseBase):
    """Schema for warehouse API responses."""
    id: int
    is_active: bool = True

    class Config:
        from_attributes = True


class NearestWarehouseResponse(BaseModel):
    """Response schema for the nearest-warehouse endpoint."""
    warehouseId: int
    warehouseName: str
    warehouseLocation: WarehouseLocationSchema
    distanceKm: float = Field(..., description="Distance from seller to warehouse in km")
