"""
Warehouse API router.

Endpoints:
  GET /api/v1/warehouse/nearest — find the nearest warehouse for a seller.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.warehouse_service import get_nearest_warehouse
from app.schemas.warehouse import NearestWarehouseResponse

router = APIRouter(prefix="/api/v1/warehouse", tags=["Warehouse"])


@router.get(
    "/nearest",
    response_model=NearestWarehouseResponse,
    summary="Get the nearest warehouse for a seller",
    description=(
        "Given a seller ID and product ID, returns the nearest active "
        "warehouse where the seller can drop off the product."
    ),
)
def nearest_warehouse(
    sellerId: int = Query(..., description="ID of the seller", gt=0),
    productId: int = Query(..., description="ID of the product", gt=0),
    db: Session = Depends(get_db),
):
    """
    Find the nearest warehouse to the seller's location.

    The Haversine formula is used to compute the great-circle distance
    between the seller and each active warehouse.
    """
    return get_nearest_warehouse(db, seller_id=sellerId, product_id=productId)
