"""
Database seeding script.

Populates the database with realistic sample data including:
  - 10 Kirana store customers across Indian cities
  - 5 sellers (FMCG, grocery, stationery brands)
  - 15 products with varied weights, categories, and fragile flags
  - 5 warehouses across major Indian logistics hubs

Idempotent: only seeds if tables are empty.
"""

from sqlalchemy.orm import Session
from app.models.customer import Customer
from app.models.seller import Seller
from app.models.product import Product
from app.models.warehouse import Warehouse


def seed_data(db: Session) -> None:
    """Insert sample data into all entity tables (if empty)."""

    # ── Only seed if customers table is empty (idempotent) ──
    if db.query(Customer).first() is not None:
        return

    # ────────────────── CUSTOMERS ──────────────────
    customers = [
        Customer(
            name="Shree Kirana Store", phone="9847000001",
            email="shree@example.com", gst_number="29AABCS1234H1Z5",
            credit_balance=5000.0, latitude=11.232, longitude=23.445495,
            address="MG Road, Koramangala", city="Bangalore", state="Karnataka", pincode="560034",
        ),
        Customer(
            name="Andheri Mini Mart", phone="9101000002",
            email="andheri@example.com", gst_number="27AADCM9876G1Z1",
            credit_balance=12000.0, latitude=19.1197, longitude=72.8464,
            address="Andheri East, SV Road", city="Mumbai", state="Maharashtra", pincode="400069",
        ),
        Customer(
            name="Rajesh General Store", phone="9876543210",
            gst_number="07AAECR5678J1Z3", credit_balance=8000.0,
            latitude=28.6139, longitude=77.2090,
            address="Chandni Chowk", city="Delhi", state="Delhi", pincode="110006",
        ),
        Customer(
            name="Patel Provisions", phone="9988776655",
            latitude=23.0225, longitude=72.5714,
            city="Ahmedabad", state="Gujarat", pincode="380001",
        ),
        Customer(
            name="Chennai Stores", phone="9112233445",
            latitude=13.0827, longitude=80.2707,
            city="Chennai", state="Tamil Nadu", pincode="600001",
        ),
        Customer(
            name="Kolkata Bazaar", phone="9001122334",
            latitude=22.5726, longitude=88.3639,
            city="Kolkata", state="West Bengal", pincode="700001",
        ),
        Customer(
            name="Hyderabad Mart", phone="9223344556",
            latitude=17.3850, longitude=78.4867,
            city="Hyderabad", state="Telangana", pincode="500001",
        ),
        Customer(
            name="Jaipur Kirana", phone="9334455667",
            latitude=26.9124, longitude=75.7873,
            city="Jaipur", state="Rajasthan", pincode="302001",
        ),
        Customer(
            name="Pune Provisions", phone="9445566778",
            latitude=18.5204, longitude=73.8567,
            city="Pune", state="Maharashtra", pincode="411001",
        ),
        Customer(
            name="Lucknow Store", phone="9556677889",
            latitude=26.8467, longitude=80.9462,
            city="Lucknow", state="Uttar Pradesh", pincode="226001",
        ),
    ]

    # ────────────────── SELLERS ──────────────────
    sellers = [
        Seller(
            name="Nestle India Distributor", phone="8001000001",
            email="nestle@example.com", gst_number="29AABCN0001H1Z1",
            latitude=12.9716, longitude=77.5946,
            city="Bangalore", state="Karnataka", rating=4.5, is_verified=True,
        ),
        Seller(
            name="Rice World Supplier", phone="8001000002",
            email="riceworld@example.com", gst_number="27AADCR0002G1Z1",
            latitude=17.3850, longitude=78.4867,
            city="Hyderabad", state="Telangana", rating=4.2, is_verified=True,
        ),
        Seller(
            name="Sugar & Spice Traders", phone="8001000003",
            gst_number="07AAECS0003J1Z3",
            latitude=28.7041, longitude=77.1025,
            city="Delhi", state="Delhi", rating=4.0, is_verified=True,
        ),
        Seller(
            name="Stationery Hub", phone="8001000004",
            latitude=19.0760, longitude=72.8777,
            city="Mumbai", state="Maharashtra", rating=3.8, is_verified=False,
        ),
        Seller(
            name="FMCG Direct", phone="8001000005",
            latitude=13.0827, longitude=80.2707,
            city="Chennai", state="Tamil Nadu", rating=4.7, is_verified=True,
        ),
    ]

    # ────────────────── PRODUCTS ──────────────────
    products = [
        # Nestle products (seller_id=1)
        Product(seller_id=1, name="Maggie 500g Packet", selling_price=10,
                weight_kg=0.5, length_cm=10, width_cm=10, height_cm=10,
                category="FMCG", is_fragile=False, min_order_qty=10),
        Product(seller_id=1, name="Nescafe Gold 200g", selling_price=450,
                weight_kg=0.25, length_cm=8, width_cm=8, height_cm=15,
                category="Beverages", is_fragile=True, min_order_qty=5),
        Product(seller_id=1, name="KitKat Box (24 pcs)", selling_price=600,
                weight_kg=1.0, length_cm=30, width_cm=20, height_cm=10,
                category="Confectionery", is_fragile=True, min_order_qty=2),

        # Rice World products (seller_id=2)
        Product(seller_id=2, name="Rice Bag 10Kg", selling_price=500,
                weight_kg=10, length_cm=100, width_cm=80, height_cm=50,
                category="Grocery", is_fragile=False, min_order_qty=1),
        Product(seller_id=2, name="Rice Bag 25Kg", selling_price=1200,
                weight_kg=25, length_cm=120, width_cm=80, height_cm=60,
                category="Grocery", is_fragile=False, min_order_qty=1),
        Product(seller_id=2, name="Basmati Premium 5Kg", selling_price=750,
                weight_kg=5, length_cm=50, width_cm=30, height_cm=15,
                category="Grocery", is_fragile=False, min_order_qty=2),

        # Sugar & Spice products (seller_id=3)
        Product(seller_id=3, name="Sugar Bag 25Kg", selling_price=700,
                weight_kg=25, length_cm=100, width_cm=90, height_cm=60,
                category="Grocery", is_fragile=False, min_order_qty=1),
        Product(seller_id=3, name="Turmeric Powder 1Kg", selling_price=180,
                weight_kg=1, length_cm=15, width_cm=10, height_cm=5,
                category="Spices", is_fragile=False, min_order_qty=5),
        Product(seller_id=3, name="Cumin Seeds 500g", selling_price=250,
                weight_kg=0.5, length_cm=12, width_cm=8, height_cm=5,
                category="Spices", is_fragile=False, min_order_qty=10),

        # Stationery Hub products (seller_id=4)
        Product(seller_id=4, name="A4 Paper Ream (500 sheets)", selling_price=350,
                weight_kg=2.5, length_cm=30, width_cm=21, height_cm=5,
                category="Stationery", is_fragile=False, min_order_qty=5),
        Product(seller_id=4, name="Glass Ink Bottles Set", selling_price=200,
                weight_kg=0.8, length_cm=20, width_cm=15, height_cm=10,
                category="Stationery", is_fragile=True, min_order_qty=3),

        # FMCG Direct products (seller_id=5)
        Product(seller_id=5, name="Hand Wash 500ml (Pack of 12)", selling_price=960,
                weight_kg=6.5, length_cm=40, width_cm=30, height_cm=25,
                category="Hygiene", is_fragile=False, min_order_qty=1),
        Product(seller_id=5, name="Coconut Oil 1L (Pack of 6)", selling_price=780,
                weight_kg=5.5, length_cm=35, width_cm=25, height_cm=20,
                category="Personal Care", is_fragile=True, min_order_qty=1,
                is_returnable=False),
        Product(seller_id=5, name="Detergent 5Kg", selling_price=450,
                weight_kg=5, length_cm=40, width_cm=25, height_cm=15,
                category="Household", is_fragile=False, min_order_qty=2),
        Product(seller_id=5, name="Floor Cleaner 2L (Pack of 4)", selling_price=520,
                weight_kg=8.5, length_cm=35, width_cm=25, height_cm=30,
                category="Household", is_fragile=False, min_order_qty=1),
    ]

    # ────────────────── WAREHOUSES ──────────────────
    warehouses = [
        Warehouse(
            name="BLR_Warehouse", latitude=12.99999, longitude=77.923273,
            city="Bangalore", state="Karnataka", max_capacity_kg=200000,
        ),
        Warehouse(
            name="MUM_Warehouse", latitude=19.07599, longitude=72.877393,
            city="Mumbai", state="Maharashtra", max_capacity_kg=250000,
        ),
        Warehouse(
            name="DEL_Warehouse", latitude=28.70410, longitude=77.102500,
            city="Delhi", state="Delhi", max_capacity_kg=300000,
        ),
        Warehouse(
            name="HYD_Warehouse", latitude=17.38500, longitude=78.486700,
            city="Hyderabad", state="Telangana", max_capacity_kg=150000,
        ),
        Warehouse(
            name="CHN_Warehouse", latitude=13.08270, longitude=80.270700,
            city="Chennai", state="Tamil Nadu", max_capacity_kg=180000,
        ),
    ]

    # ── Bulk insert ──
    db.add_all(customers)
    db.add_all(sellers)
    db.commit()  # commit sellers first so product FKs resolve

    db.add_all(products)
    db.add_all(warehouses)
    db.commit()

    print("✅ Database seeded with sample data.")
