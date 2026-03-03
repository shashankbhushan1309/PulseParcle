"""
Warehouse Service — business logic for finding the nearest warehouse.

Uses Haversine distance and in-memory caching.
"""

from sqlalchemy.orm import Session

from app.crud.seller import get_seller_by_id
from app.crud.product import get_product_by_id
from app.crud.warehouse import get_all_warehouses
from app.exceptions.handlers import (
    EntityNotFoundException,
    NoWarehouseAvailableException,
)
from app.utils.distance import haversine_distance
from app.utils.cache import cache_get, cache_set, build_cache_key
from app.schemas.warehouse import NearestWarehouseResponse, WarehouseLocationSchema


def get_nearest_warehouse(
    db: Session,
    seller_id: int,
    product_id: int,
) -> NearestWarehouseResponse:
    """
    Find the nearest active warehouse to the given seller's location.

    Steps:
      1. Validate seller and product exist.
      2. Check the cache for a previous result.
      3. Compute Haversine distance from the seller to every active warehouse.
      4. Return the closest warehouse with its distance.

    Args:
        db: Active database session.
        seller_id: ID of the seller dropping off items.
        product_id: ID of the product (used for validation & cache key).

    Returns:
        NearestWarehouseResponse with warehouse details and distance.

    Raises:
        EntityNotFoundException: If seller or product not found.
        NoWarehouseAvailableException: If no active warehouses exist.
    """
    # --- Validate entities ---
    seller = get_seller_by_id(db, seller_id)
    if not seller:
        raise EntityNotFoundException("Seller", seller_id)

    product = get_product_by_id(db, product_id)
    if not product:
        raise EntityNotFoundException("Product", product_id)

    # --- Check cache ---
    cache_key = build_cache_key("nearest_warehouse", seller_id, product_id)
    cached = cache_get(cache_key)
    if cached is not None:
        return cached

    # --- Retrieve all active warehouses ---
    warehouses = get_all_warehouses(db)
    if not warehouses:
        raise NoWarehouseAvailableException()

    # --- Find nearest warehouse ---
    nearest = None
    min_distance = float("inf")

    for wh in warehouses:
        dist = haversine_distance(
            seller.latitude, seller.longitude,
            wh.latitude, wh.longitude,
        )
        if dist < min_distance:
            min_distance = dist
            nearest = wh

    result = NearestWarehouseResponse(
        warehouseId=nearest.id,
        warehouseName=nearest.name,
        warehouseLocation=WarehouseLocationSchema(
            lat=nearest.latitude, long=nearest.longitude
        ),
        distanceKm=min_distance,
    )

    # --- Store in cache ---
    cache_set(cache_key, result)

    return result
