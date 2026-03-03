"""
Shipping API router.

Endpoints:
  GET  /api/v1/shipping-charge           — shipping charge from warehouse to customer
  POST /api/v1/shipping-charge/calculate  — combined nearest-warehouse + shipping charge
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.shipping_service import (
    calculate_shipping_charge,
    calculate_full_shipping,
)
from app.schemas.shipping import (
    ShippingChargeResponse,
    CalculateShippingRequest,
    CalculateShippingResponse,
)

router = APIRouter(prefix="/api/v1/shipping-charge", tags=["Shipping"])


@router.get(
    "",
    response_model=ShippingChargeResponse,
    summary="Get shipping charge from warehouse to customer",
    description=(
        "Given a warehouse ID, customer ID, and delivery speed, computes "
        "the shipping charge based on distance, transport mode, and speed surcharge."
    ),
)
def get_shipping_charge(
    warehouseId: int = Query(..., description="Source warehouse ID", gt=0),
    customerId: int = Query(..., description="Destination customer ID", gt=0),
    deliverySpeed: str = Query(
        ..., description="'standard' or 'express'", pattern="^(standard|express)$"
    ),
    productId: int | None = Query(
        default=None, description="Optional product ID for weight lookup", gt=0
    ),
    quantity: int = Query(default=1, description="Number of units", ge=1),
    db: Session = Depends(get_db),
):
    """
    Compute the shipping charge between a warehouse and a customer.

    The charge is determined by:
      - Distance (Haversine formula)
      - Transport mode (MiniVan / Truck / Aeroplane)
      - Delivery speed surcharge (Standard / Express)
      - Fragile item surcharge (if applicable)
    """
    return calculate_shipping_charge(
        db=db,
        warehouse_id=warehouseId,
        customer_id=customerId,
        delivery_speed=deliverySpeed,
        product_id=productId,
        quantity=quantity,
    )


@router.post(
    "/calculate",
    response_model=CalculateShippingResponse,
    summary="Calculate shipping charges for seller → customer",
    description=(
        "Given a seller ID and customer ID, finds the nearest warehouse, "
        "then computes the shipping charge from that warehouse to the customer."
    ),
)
def calculate_shipping(
    request: CalculateShippingRequest,
    db: Session = Depends(get_db),
):
    """
    Combined endpoint: nearest warehouse + shipping charge calculation.

    Steps:
      1. Find the nearest warehouse to the seller.
      2. Compute shipping charge from that warehouse to the customer.
    """
    return calculate_full_shipping(
        db=db,
        seller_id=request.sellerId,
        customer_id=request.customerId,
        delivery_speed=request.deliverySpeed,
        product_id=request.productId,
        quantity=request.quantity,
    )
