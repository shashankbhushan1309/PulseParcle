"""
Entity management API router.

CRUD endpoints for Customers, Sellers, Products, and Warehouses.
These support data entry and retrieval beyond the core shipping APIs.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db

from app.crud.customer import get_customer_by_id, get_all_customers, create_customer
from app.crud.seller import get_seller_by_id, get_all_sellers, create_seller
from app.crud.product import get_product_by_id, get_all_products, create_product
from app.crud.warehouse import get_warehouse_by_id, get_all_warehouses, create_warehouse

from app.schemas.customer import CustomerCreate, CustomerOut
from app.schemas.seller import SellerCreate, SellerOut
from app.schemas.product import ProductCreate, ProductOut
from app.schemas.warehouse import WarehouseCreate, WarehouseOut

from app.exceptions.handlers import EntityNotFoundException

router = APIRouter(prefix="/api/v1", tags=["Entities"])


# ────────────────────────── CUSTOMERS ──────────────────────────

@router.post("/customers", response_model=CustomerOut, status_code=201, summary="Create a customer")
def create_new_customer(customer: CustomerCreate, db: Session = Depends(get_db)):
    """Register a new Kirana store customer."""
    return create_customer(db, customer)


@router.get("/customers", response_model=List[CustomerOut], summary="List all customers")
def list_customers(
    skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return get_all_customers(db, skip, limit)


@router.get("/customers/{customer_id}", response_model=CustomerOut, summary="Get a customer by ID")
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = get_customer_by_id(db, customer_id)
    if not customer:
        raise EntityNotFoundException("Customer", customer_id)
    return customer


# ────────────────────────── SELLERS ──────────────────────────

@router.post("/sellers", response_model=SellerOut, status_code=201, summary="Create a seller")
def create_new_seller(seller: SellerCreate, db: Session = Depends(get_db)):
    """Register a new product seller."""
    return create_seller(db, seller)


@router.get("/sellers", response_model=List[SellerOut], summary="List all sellers")
def list_sellers(
    skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return get_all_sellers(db, skip, limit)


@router.get("/sellers/{seller_id}", response_model=SellerOut, summary="Get a seller by ID")
def get_seller(seller_id: int, db: Session = Depends(get_db)):
    seller = get_seller_by_id(db, seller_id)
    if not seller:
        raise EntityNotFoundException("Seller", seller_id)
    return seller


# ────────────────────────── PRODUCTS ──────────────────────────

@router.post("/products", response_model=ProductOut, status_code=201, summary="Create a product")
def create_new_product(product: ProductCreate, db: Session = Depends(get_db)):
    """Add a new product listing for an existing seller."""
    return create_product(db, product)


@router.get("/products", response_model=List[ProductOut], summary="List all products")
def list_products(
    skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return get_all_products(db, skip, limit)


@router.get("/products/{product_id}", response_model=ProductOut, summary="Get a product by ID")
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = get_product_by_id(db, product_id)
    if not product:
        raise EntityNotFoundException("Product", product_id)
    return product


# ────────────────────────── WAREHOUSES ──────────────────────────

@router.post("/warehouses", response_model=WarehouseOut, status_code=201, summary="Create a warehouse")
def create_new_warehouse(warehouse: WarehouseCreate, db: Session = Depends(get_db)):
    """Register a new fulfilment warehouse."""
    return create_warehouse(db, warehouse)


@router.get("/warehouses", response_model=List[WarehouseOut], summary="List all warehouses")
def list_warehouses(db: Session = Depends(get_db)):
    return get_all_warehouses(db)


@router.get("/warehouses/{warehouse_id}", response_model=WarehouseOut, summary="Get a warehouse by ID")
def get_warehouse(warehouse_id: int, db: Session = Depends(get_db)):
    warehouse = get_warehouse_by_id(db, warehouse_id)
    if not warehouse:
        raise EntityNotFoundException("Warehouse", warehouse_id)
    return warehouse
