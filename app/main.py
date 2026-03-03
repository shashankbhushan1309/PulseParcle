"""
ParcelPulse — FastAPI Application Entry Point.

Initialises the app, registers routers and exception handlers,
creates database tables, seeds sample data, and serves the frontend.
"""

import os
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.database import engine, Base, SessionLocal
from app.exceptions.handlers import register_exception_handlers
from app.routers import warehouse, shipping, entities
from app.routers import orders as orders_router
from app.seed import seed_data

# Import all models so SQLAlchemy sees them before create_all
from app.models import customer, seller, product, order  # noqa: F401
from app.models import warehouse as warehouse_model  # noqa: F401

# Path to the static frontend directory
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup / shutdown lifecycle.
    - Creates all tables.
    - Seeds sample data.
    """
    # ── Startup ──
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()
    yield
    # ── Shutdown ── (nothing needed for now)


# ── Create FastAPI application ──
app = FastAPI(
    title="ParcelPulse",
    description=(
        "B2B E-Commerce Shipping Charge Estimator — "
        "helps Kirana stores estimate shipping costs in a B2B marketplace."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS (allow all origins for development) ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register exception handlers ──
register_exception_handlers(app)

# ── Include routers ──
app.include_router(warehouse.router)
app.include_router(shipping.router)
app.include_router(entities.router)
app.include_router(orders_router.router)


# ── Health check ──
@app.get("/health", tags=["Health"])
def health_check():
    """Simple health-check endpoint."""
    return {"status": "healthy", "service": "ParcelPulse", "version": "1.0.0"}


# ── Serve frontend ──
@app.get("/", include_in_schema=False)
async def serve_frontend():
    """Serve the ParcelPulse frontend SPA."""
    return FileResponse(STATIC_DIR / "index.html")


# Mount static files (CSS, JS) — must be after API routes
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
