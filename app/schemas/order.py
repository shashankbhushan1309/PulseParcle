"""
Pydantic schemas for Order entity — request/response validation.

Covers order placement, order listing, and status updates.
"""

from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime


class PlaceOrderRequest(BaseModel):
    """Request body for placing a new order."""
    sellerId: int
    customerId: int
    productId: int
    quantity: int = Field(default=1, ge=1, description="Number of units to order")
    deliverySpeed: str = Field(..., pattern="^(standard|express)$")
    deliveryNotes: Optional[str] = Field(default=None, max_length=500, description="Special instructions")
    paymentMethod: str = Field(default="cod", pattern="^(cod|credit|paid)$", description="Payment method")


class OrderSummary(BaseModel):
    """Compact order info for listing."""
    id: int
    orderNumber: str
    customerName: str
    sellerName: str
    productName: str
    quantity: int
    totalAmount: float
    shippingCharge: float
    status: str
    paymentStatus: str
    deliverySpeed: str
    createdAt: datetime

    class Config:
        from_attributes = True


class OrderDetail(BaseModel):
    """Full order detail response."""
    id: int
    orderNumber: str
    customerId: int
    customerName: str
    sellerId: int
    sellerName: str
    productId: int
    productName: str
    quantity: int
    productPrice: float
    totalProductCost: float
    shippingCharge: float
    totalAmount: float
    warehouseId: int
    warehouseName: str
    deliverySpeed: str
    transportMode: Optional[str]
    distanceKm: Optional[float]
    status: str
    paymentStatus: str
    gstInvoiceNumber: Optional[str]
    deliveryNotes: Optional[str]
    estimatedDeliveryDate: Optional[datetime]
    createdAt: datetime
    updatedAt: datetime

    class Config:
        from_attributes = True


class PlaceOrderResponse(BaseModel):
    """Response after successfully placing an order."""
    message: str
    order: OrderDetail


class UpdateOrderStatusRequest(BaseModel):
    """Request to update order status."""
    status: str = Field(..., pattern="^(confirmed|shipped|out_for_delivery|delivered|cancelled)$")
