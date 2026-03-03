"""
Order API router — Kirana-owner order management.

Endpoints:
  POST  /api/v1/orders                  — Place a new order
  GET   /api/v1/orders                  — List all orders
  GET   /api/v1/orders/{id}             — Get order details
  PATCH /api/v1/orders/{id}/status      — Update order status
  GET   /api/v1/orders/customer/{id}    — Orders for a specific customer
  GET   /api/v1/orders/stats            — Order statistics (count, revenue)
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.services.order_service import place_order, change_order_status
from app.crud.order import (
    get_all_orders, get_order_by_id,
    get_orders_by_customer, get_order_count, get_total_revenue,
)
from app.exceptions.handlers import EntityNotFoundException
from app.schemas.order import (
    PlaceOrderRequest, PlaceOrderResponse, OrderDetail,
    OrderSummary, UpdateOrderStatusRequest,
)

router = APIRouter(prefix="/api/v1/orders", tags=["Orders"])


def _order_to_detail(order) -> OrderDetail:
    """Convert an Order ORM object to an OrderDetail Pydantic model."""
    return OrderDetail(
        id=order.id,
        orderNumber=order.order_number,
        customerId=order.customer_id,
        customerName=order.customer.name if order.customer else "—",
        sellerId=order.seller_id,
        sellerName=order.seller.name if order.seller else "—",
        productId=order.product_id,
        productName=order.product.name if order.product else "—",
        quantity=order.quantity,
        productPrice=order.product_price,
        totalProductCost=order.total_product_cost,
        shippingCharge=order.shipping_charge,
        totalAmount=order.total_amount,
        warehouseId=order.warehouse_id,
        warehouseName=order.warehouse.name if order.warehouse else "—",
        deliverySpeed=order.delivery_speed,
        transportMode=order.transport_mode,
        distanceKm=order.distance_km,
        status=order.status,
        paymentStatus=order.payment_status,
        gstInvoiceNumber=order.gst_invoice_number,
        deliveryNotes=order.delivery_notes,
        estimatedDeliveryDate=order.estimated_delivery_date,
        createdAt=order.created_at,
        updatedAt=order.updated_at,
    )


def _order_to_summary(order) -> OrderSummary:
    """Convert an Order ORM object to a compact OrderSummary."""
    return OrderSummary(
        id=order.id,
        orderNumber=order.order_number,
        customerName=order.customer.name if order.customer else "—",
        sellerName=order.seller.name if order.seller else "—",
        productName=order.product.name if order.product else "—",
        quantity=order.quantity,
        totalAmount=order.total_amount,
        shippingCharge=order.shipping_charge,
        status=order.status,
        paymentStatus=order.payment_status,
        deliverySpeed=order.delivery_speed,
        createdAt=order.created_at,
    )


@router.post("", response_model=PlaceOrderResponse, status_code=201, summary="Place a new order")
def api_place_order(request: PlaceOrderRequest, db: Session = Depends(get_db)):
    """
    Place a new B2B order as a Kirana store owner.

    The system automatically:
    - Finds the nearest warehouse to the seller
    - Calculates the shipping charge
    - Generates a GST invoice number
    - Estimates the delivery date
    """
    order = place_order(
        db=db,
        seller_id=request.sellerId,
        customer_id=request.customerId,
        product_id=request.productId,
        quantity=request.quantity,
        delivery_speed=request.deliverySpeed,
        delivery_notes=request.deliveryNotes,
        payment_method=request.paymentMethod,
    )
    return PlaceOrderResponse(
        message=f"Order {order.order_number} placed successfully!",
        order=_order_to_detail(order),
    )


@router.get("", response_model=List[OrderSummary], summary="List all orders")
def api_list_orders(
    skip: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """List all orders in the system, newest first."""
    orders = get_all_orders(db, skip, limit)
    return [_order_to_summary(o) for o in orders]


@router.get("/stats", summary="Order statistics")
def api_order_stats(db: Session = Depends(get_db)):
    """Get aggregated order statistics — total count and revenue."""
    return {
        "totalOrders": get_order_count(db),
        "totalRevenue": round(get_total_revenue(db), 2),
    }


@router.get("/{order_id}", response_model=OrderDetail, summary="Get order details")
def api_get_order(order_id: int, db: Session = Depends(get_db)):
    """Retrieve full details of a specific order."""
    order = get_order_by_id(db, order_id)
    if not order:
        raise EntityNotFoundException("Order", order_id)
    return _order_to_detail(order)


@router.patch("/{order_id}/status", response_model=OrderDetail, summary="Update order status")
def api_update_order_status(
    order_id: int,
    request: UpdateOrderStatusRequest,
    db: Session = Depends(get_db),
):
    """
    Update the status of an order.

    Valid flow: placed → confirmed → shipped → out_for_delivery → delivered
    Can cancel from any status except 'delivered'.
    """
    order = change_order_status(db, order_id, request.status)
    return _order_to_detail(order)


@router.get("/customer/{customer_id}", response_model=List[OrderSummary], summary="Orders by customer")
def api_orders_by_customer(
    customer_id: int,
    skip: int = Query(0, ge=0), limit: int = Query(50, ge=1),
    db: Session = Depends(get_db),
):
    """Get all orders for a specific Kirana store customer."""
    orders = get_orders_by_customer(db, customer_id, skip, limit)
    return [_order_to_summary(o) for o in orders]
