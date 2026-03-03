"""
Shipping Service — business logic for computing shipping charges.

Combines:
  - Transport Strategy (rate by distance)
  - Delivery Speed Factory (surcharge)
  - Fragile item surcharge (₹50 flat if product is fragile)
  - In-memory caching
"""

from sqlalchemy.orm import Session

from app.crud.customer import get_customer_by_id
from app.crud.product import get_product_by_id
from app.crud.warehouse import get_warehouse_by_id
from app.crud.seller import get_seller_by_id
from app.exceptions.handlers import EntityNotFoundException
from app.utils.distance import haversine_distance
from app.utils.cache import cache_get, cache_set, build_cache_key
from app.services.transport_strategy import TransportStrategyFactory
from app.services.delivery_speed import DeliverySpeedFactory
from app.services.warehouse_service import get_nearest_warehouse
from app.schemas.shipping import (
    ShippingChargeResponse,
    ShippingChargeBreakdown,
    CalculateShippingResponse,
    NearestWarehouseInfo,
)
from app.schemas.warehouse import WarehouseLocationSchema

# Flat surcharge for fragile items (₹)
FRAGILE_SURCHARGE = 50.0


def calculate_shipping_charge(
    db: Session,
    warehouse_id: int,
    customer_id: int,
    delivery_speed: str,
    product_id: int | None = None,
    quantity: int = 1,
) -> ShippingChargeResponse:
    """
    Compute the shipping charge from a warehouse to a customer.

    Calculation:
      1. Distance (Haversine) between warehouse and customer.
      2. Transport mode selected by distance → base cost = distance × rate × weight.
      3. Delivery speed surcharge (Standard ₹10 / Express ₹10 + ₹1.2/kg).
      4. Optional fragile surcharge (₹50 flat).
      5. Total = base cost + speed surcharge + fragile surcharge.

    Args:
        db: Active database session.
        warehouse_id: Source warehouse ID.
        customer_id: Destination customer ID.
        delivery_speed: 'standard' or 'express'.
        product_id: Optional product ID (for weight & fragile check).
        quantity: Number of units (multiplied by unit weight).

    Returns:
        ShippingChargeResponse with total and breakdown.

    Raises:
        EntityNotFoundException: If warehouse, customer, or product not found.
    """
    # --- Check cache ---
    cache_key = build_cache_key(
        "shipping_charge", warehouse_id, customer_id,
        delivery_speed, product_id, quantity
    )
    cached = cache_get(cache_key)
    if cached is not None:
        return cached

    # --- Validate entities ---
    warehouse = get_warehouse_by_id(db, warehouse_id)
    if not warehouse:
        raise EntityNotFoundException("Warehouse", warehouse_id)

    customer = get_customer_by_id(db, customer_id)
    if not customer:
        raise EntityNotFoundException("Customer", customer_id)

    # --- Determine weight and fragile flag ---
    weight_kg = 1.0  # default weight if no product specified
    is_fragile = False
    if product_id is not None:
        product = get_product_by_id(db, product_id)
        if not product:
            raise EntityNotFoundException("Product", product_id)
        weight_kg = product.weight_kg
        is_fragile = product.is_fragile

    total_weight = weight_kg * quantity

    # --- Compute distance ---
    distance_km = haversine_distance(
        warehouse.latitude, warehouse.longitude,
        customer.latitude, customer.longitude,
    )

    # --- Strategy: transport mode ---
    transport = TransportStrategyFactory.get_strategy(distance_km)
    base_cost = transport.calculate_cost(distance_km, total_weight)

    # --- Factory: delivery speed surcharge ---
    speed_calc = DeliverySpeedFactory.get_calculator(delivery_speed)
    speed_surcharge = speed_calc.calculate_surcharge(total_weight)

    # --- Fragile surcharge ---
    fragile_surcharge = FRAGILE_SURCHARGE if is_fragile else 0.0

    # --- Total ---
    total_charge = round(base_cost + speed_surcharge + fragile_surcharge, 2)

    breakdown = ShippingChargeBreakdown(
        distanceKm=distance_km,
        transportMode=transport.mode_name,
        ratePerKmPerKg=transport.rate_per_km_per_kg,
        totalWeightKg=total_weight,
        baseCost=base_cost,
        deliverySpeed=speed_calc.speed_name,
        speedSurcharge=speed_surcharge,
        fragileSurcharge=fragile_surcharge,
        totalCharge=total_charge,
    )

    result = ShippingChargeResponse(
        shippingCharge=total_charge,
        breakdown=breakdown,
    )

    # --- Store in cache ---
    cache_set(cache_key, result)

    return result


def calculate_full_shipping(
    db: Session,
    seller_id: int,
    customer_id: int,
    delivery_speed: str,
    product_id: int | None = None,
    quantity: int = 1,
) -> CalculateShippingResponse:
    """
    Combined endpoint logic:
      1. Find the nearest warehouse to the seller.
      2. Calculate shipping charge from that warehouse to the customer.

    Args:
        db: Active database session.
        seller_id: Seller dropping off items.
        customer_id: Customer receiving the shipment.
        delivery_speed: 'standard' or 'express'.
        product_id: Optional product ID.
        quantity: Number of units.

    Returns:
        CalculateShippingResponse with warehouse info and shipping charge.
    """
    # Step 1: nearest warehouse
    nearest = get_nearest_warehouse(db, seller_id, product_id or 0)

    # Step 2: shipping charge from that warehouse
    charge_resp = calculate_shipping_charge(
        db=db,
        warehouse_id=nearest.warehouseId,
        customer_id=customer_id,
        delivery_speed=delivery_speed,
        product_id=product_id,
        quantity=quantity,
    )

    return CalculateShippingResponse(
        shippingCharge=charge_resp.shippingCharge,
        nearestWarehouse=NearestWarehouseInfo(
            warehouseId=nearest.warehouseId,
            warehouseName=nearest.warehouseName,
            warehouseLocation=nearest.warehouseLocation,
            distanceFromSellerKm=nearest.distanceKm,
        ),
        breakdown=charge_resp.breakdown,
    )
