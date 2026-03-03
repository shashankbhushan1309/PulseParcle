# ParcelPulse

Shipping charge estimator for a B2B e-commerce marketplace. Think Flipkart/Amazon but for Kirana store owners who need to order products in bulk from sellers.

Built with FastAPI (Python) + a vanilla JS frontend. Everything runs from a single command.

## What it does

- Calculates shipping charges based on distance, weight, transport mode, and delivery speed
- Finds the nearest warehouse for any seller using the Haversine formula
- Lets you place B2B orders with auto-calculated shipping, GST invoicing, and delivery estimates
- Manages customers, sellers, products, and warehouses (full CRUD)
- Caches repeated lookups in memory so the same query doesn't hit the DB again

## Getting started

You need Python 3.10+ installed. That's it.

```bash
# install dependencies
pip install -r requirements.txt

# start the server
uvicorn app.main:app --reload
```

This starts both the backend and frontend. On first run it creates the database and seeds it with sample data (10 customers, 5 sellers, 15 products, 5 warehouses) so you can test right away.

Open http://localhost:8000 for the dashboard, or http://localhost:8000/docs for the Swagger API playground.

## How shipping charges work

When a customer orders from a seller:
1. The seller drops items at the **nearest warehouse** (calculated using lat/long)
2. Items are shipped from the warehouse to the customer
3. The charge depends on distance, weight, and delivery speed

**Transport rates** (picked automatically by distance):

| Mode | Distance | Rate |
|------|----------|------|
| MiniVan | 0–100 km | ₹3/km/kg |
| Truck | 100–500 km | ₹2/km/kg |
| Aeroplane | 500+ km | ₹1/km/kg |

**Delivery speed surcharges:**
- Standard: flat ₹10
- Express: ₹10 + ₹1.2 per kg

Fragile items get an extra ₹50.

## API endpoints

The three main ones from the assignment:

```
GET  /api/v1/warehouse/nearest?sellerId=1&productId=1
GET  /api/v1/shipping-charge?warehouseId=1&customerId=1&deliverySpeed=standard
POST /api/v1/shipping-charge/calculate  (body: {sellerId, customerId, deliverySpeed})
```

Beyond that, there are CRUD endpoints for all entities (`/api/v1/customers`, `/sellers`, `/products`, `/warehouses`) and order management (`/api/v1/orders`). Full list is in Swagger at `/docs`.

## Project structure

```
app/
├── main.py              # app setup, startup, router registration
├── config.py            # env config (database url, cache settings)
├── database.py          # SQLAlchemy engine + session
├── seed.py              # sample data
├── models/              # database models (Customer, Seller, Product, Warehouse, Order)
├── schemas/             # request/response validation (Pydantic)
├── crud/                # database queries
├── services/
│   ├── transport_strategy.py   # Strategy pattern for transport rates
│   ├── delivery_speed.py       # Factory pattern for speed surcharges
│   ├── warehouse_service.py    # nearest warehouse logic + caching
│   ├── shipping_service.py     # charge calculation + caching
│   └── order_service.py        # order placement, GST, status management
├── routers/             # API endpoints
├── utils/               # haversine distance, cache helpers
└── exceptions/          # custom error classes

static/                  # frontend (HTML + CSS + JS, served by FastAPI)
tests/                   # 53 tests
```

## Design decisions

**Strategy pattern** for transport modes — each mode (MiniVan, Truck, Aeroplane) is a separate class with its own rate. A factory picks the right one based on distance. Makes it easy to add new modes later.

**Factory pattern** for delivery speeds — Standard and Express are separate calculator classes. Adding a new speed tier (say "Same Day") means just adding one class and registering it.

**In-memory caching** using `cachetools.TTLCache` — the nearest warehouse and shipping charge responses are cached for 5 minutes. Same seller+product combo doesn't hit the database twice. Configurable via `.env`.

**SQLite for development** — zero setup, database is just a file. The code works with PostgreSQL too (just change `DATABASE_URL` in `.env`), since SQLAlchemy handles the abstraction.

## Running tests

```bash
pytest tests/ -v
```

53 tests covering the shipping API, warehouse API, transport strategies, delivery speed calculations, and the Haversine distance formula.

## Environment variables

Set these in `.env` if you want to change defaults:

```
DATABASE_URL=sqlite:///./parcelpulse.db
CACHE_TTL=300
CACHE_MAXSIZE=256
```

## Docker (optional)

If you want to run with PostgreSQL:

```bash
docker-compose up -d
```

This is completely optional. For local development and the assignment, just use `uvicorn` directly.

## Extended entities

I went beyond the basic attributes from the assignment spec. Some additions:

- **Customers**: GST number, credit balance, full address, pincode
- **Sellers**: rating, verification status, GST number
- **Products**: category, fragile flag, minimum order quantity (MOQ), returnable flag, dimensions
- **Warehouses**: capacity tracking (max + current load), city/state
- **Orders**: status workflow (placed → confirmed → shipped → delivered), payment methods (COD/credit/prepaid), GST invoicing, delivery notes, estimated delivery date
