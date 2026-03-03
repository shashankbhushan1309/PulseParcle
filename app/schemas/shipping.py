"""
Pydantic schemas for Shipping Charge endpoints — request/response validation.
"""

from typing import Optional
from pydantic import BaseModel, Field
from app.schemas.warehouse import WarehouseLocationSchema


class ShippingChargeBreakdown(BaseModel):
    """Detailed breakdown of how the shipping charge was computed."""
    distanceKm: float = Field(..., description="Distance between warehouse and customer")
    transportMode: str = Field(..., description="MiniVan / Truck / Aeroplane")
    ratePerKmPerKg: float
    totalWeightKg: float
    baseCost: float = Field(..., description="distance × rate × weight")
    deliverySpeed: str
    speedSurcharge: float
    fragileSurcharge: float = Field(default=0.0)
    totalCharge: float


class ShippingChargeResponse(BaseModel):
    """Response for GET /api/v1/shipping-charge."""
    shippingCharge: float
    breakdown: ShippingChargeBreakdown


class CalculateShippingRequest(BaseModel):
    """Request body for POST /api/v1/shipping-charge/calculate."""
    sellerId: int
    customerId: int
    productId: Optional[int] = Field(
        default=None,
        description="Optional product ID; if omitted, weight defaults to 1 kg"
    )
    deliverySpeed: str = Field(
        ...,
        pattern="^(standard|express)$",
        description="Must be 'standard' or 'express'"
    )
    quantity: int = Field(default=1, ge=1, description="Number of units")


class NearestWarehouseInfo(BaseModel):
    """Sub-schema for warehouse info inside the combined response."""
    warehouseId: int
    warehouseName: str
    warehouseLocation: WarehouseLocationSchema
    distanceFromSellerKm: float


class CalculateShippingResponse(BaseModel):
    """Response for POST /api/v1/shipping-charge/calculate."""
    shippingCharge: float
    nearestWarehouse: NearestWarehouseInfo
    breakdown: ShippingChargeBreakdown
