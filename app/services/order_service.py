"""
Order Service — business logic for placing and managing orders.

A Kirana owner's journey:
  1. Select a product from a seller
  2. System finds the nearest warehouse (Haversine)
  3. System calculates shipping (Strategy + Factory patterns)
  4. Order is placed with all details
  5. GST invoice number is auto-generated
  6. Estimated delivery date is computed based on distance
"""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.crud.customer import get_customer_by_id
from app.crud.seller import get_seller_by_id
from app.crud.product import get_product_by_id
from app.crud.order import create_order, get_order_by_id, update_order_status, get_order_count
from app.services.warehouse_service import get_nearest_warehouse
from app.services.shipping_service import calculate_shipping_charge
from app.exceptions.handlers import EntityNotFoundException, InvalidParameterException


def _generate_order_number(db: Session) -> str:
    """Generate a human-readable order number like PP-2026-00042."""
    count = get_order_count(db) + 1
    year = datetime.utcnow().year
    return f"PP-{year}-{count:05d}"


def _generate_gst_invoice(order_number: str) -> str:
    """Generate a GST invoice number from the order number."""
    return f"GST-{order_number}"


def _estimate_delivery_date(distance_km: float, speed: str) -> datetime:
    """
    Estimate delivery date based on distance and speed.
    - Express: ~1 day per 500km (min 1 day)
    - Standard: ~1 day per 300km (min 2 days)
    """
    if speed == "express":
        days = max(1, int(distance_km / 500) + 1)
    else:
        days = max(2, int(distance_km / 300) + 1)
    return datetime.utcnow() + timedelta(days=days)


def place_order(
    db: Session,
    seller_id: int,
    customer_id: int,
    product_id: int,
    quantity: int,
    delivery_speed: str,
    delivery_notes: str | None = None,
    payment_method: str = "cod",
) -> dict:
    """
    Place a new order — the core Kirana-owner workflow.

    Steps:
      1. Validate all entities exist
      2. Check minimum order quantity
      3. Find nearest warehouse
      4. Calculate shipping charge
      5. Compute totals, generate invoice, estimate delivery
      6. Persist order

    Returns:
        dict with order data ready for the response schema.
    """
    # ── Validate entities ──
    customer = get_customer_by_id(db, customer_id)
    if not customer:
        raise EntityNotFoundException("Customer", customer_id)

    seller = get_seller_by_id(db, seller_id)
    if not seller:
        raise EntityNotFoundException("Seller", seller_id)

    product = get_product_by_id(db, product_id)
    if not product:
        raise EntityNotFoundException("Product", product_id)

    # ── Check minimum order quantity ──
    if quantity < product.min_order_qty:
        raise InvalidParameterException(
            f"Minimum order quantity for '{product.name}' is {product.min_order_qty}. "
            f"You requested {quantity}."
        )

    # ── Find nearest warehouse ──
    nearest_wh = get_nearest_warehouse(db, seller_id, product_id)

    # ── Calculate shipping ──
    shipping_resp = calculate_shipping_charge(
        db=db,
        warehouse_id=nearest_wh.warehouseId,
        customer_id=customer_id,
        delivery_speed=delivery_speed,
        product_id=product_id,
        quantity=quantity,
    )

    # ── Compute totals ──
    total_product_cost = round(product.selling_price * quantity, 2)
    total_amount = round(total_product_cost + shipping_resp.shippingCharge, 2)
    order_number = _generate_order_number(db)

    # ── Create the order ──
    order = create_order(db, {
        "order_number": order_number,
        "customer_id": customer_id,
        "seller_id": seller_id,
        "product_id": product_id,
        "quantity": quantity,
        "product_price": product.selling_price,
        "total_product_cost": total_product_cost,
        "shipping_charge": shipping_resp.shippingCharge,
        "total_amount": total_amount,
        "warehouse_id": nearest_wh.warehouseId,
        "delivery_speed": delivery_speed,
        "transport_mode": shipping_resp.breakdown.transportMode,
        "distance_km": shipping_resp.breakdown.distanceKm,
        "status": "placed",
        "payment_status": payment_method,
        "gst_invoice_number": _generate_gst_invoice(order_number),
        "delivery_notes": delivery_notes,
        "estimated_delivery_date": _estimate_delivery_date(
            shipping_resp.breakdown.distanceKm, delivery_speed
        ),
    })

    return order


def change_order_status(db: Session, order_id: int, new_status: str):
    """
    Update the status of an order.

    Valid transitions: placed → confirmed → shipped → out_for_delivery → delivered
    Also supports: any → cancelled
    """
    order = get_order_by_id(db, order_id)
    if not order:
        raise EntityNotFoundException("Order", order_id)

    valid_flow = ["placed", "confirmed", "shipped", "out_for_delivery", "delivered"]

    if new_status == "cancelled":
        # Can cancel from any status except delivered
        if order.status == "delivered":
            raise InvalidParameterException("Cannot cancel a delivered order.")
    elif new_status in valid_flow:
        current_idx = valid_flow.index(order.status) if order.status in valid_flow else -1
        target_idx = valid_flow.index(new_status)
        if target_idx <= current_idx:
            raise InvalidParameterException(
                f"Cannot change status from '{order.status}' to '{new_status}'. "
                f"Status can only move forward."
            )
    else:
        raise InvalidParameterException(f"Invalid status: '{new_status}'.")

    return update_order_status(db, order_id, new_status)
