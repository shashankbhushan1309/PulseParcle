"""
Integration tests for the Shipping Charge API endpoints.
"""

import pytest


class TestShippingChargeGetAPI:
    """Test GET /api/v1/shipping-charge."""

    def test_valid_standard_request(self, client):
        """Should return shipping charge with breakdown."""
        resp = client.get(
            "/api/v1/shipping-charge"
            "?warehouseId=1&customerId=1&deliverySpeed=standard&productId=1&quantity=1"
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "shippingCharge" in data
        assert data["shippingCharge"] > 0
        assert "breakdown" in data
        bd = data["breakdown"]
        assert bd["deliverySpeed"] == "standard"
        assert bd["speedSurcharge"] == 10.0
        assert bd["totalCharge"] == data["shippingCharge"]

    def test_valid_express_request(self, client):
        """Express should cost more than standard for the same route."""
        standard = client.get(
            "/api/v1/shipping-charge"
            "?warehouseId=1&customerId=2&deliverySpeed=standard&productId=4&quantity=1"
        ).json()["shippingCharge"]

        express = client.get(
            "/api/v1/shipping-charge"
            "?warehouseId=1&customerId=2&deliverySpeed=express&productId=4&quantity=1"
        ).json()["shippingCharge"]

        assert express > standard

    def test_fragile_product_surcharge(self, client):
        """Fragile product (id=2, Nescafe Gold) should include ₹50 surcharge."""
        resp = client.get(
            "/api/v1/shipping-charge"
            "?warehouseId=1&customerId=1&deliverySpeed=standard&productId=2"
        )
        assert resp.status_code == 200
        bd = resp.json()["breakdown"]
        assert bd["fragileSurcharge"] == 50.0

    def test_non_fragile_no_surcharge(self, client):
        """Non-fragile product (id=1, Maggie) should have 0 fragile surcharge."""
        resp = client.get(
            "/api/v1/shipping-charge"
            "?warehouseId=1&customerId=1&deliverySpeed=standard&productId=1"
        )
        assert resp.status_code == 200
        bd = resp.json()["breakdown"]
        assert bd["fragileSurcharge"] == 0.0

    def test_quantity_multiplier(self, client):
        """Quantity 2 should yield higher cost than quantity 1."""
        q1 = client.get(
            "/api/v1/shipping-charge"
            "?warehouseId=1&customerId=1&deliverySpeed=standard&productId=1&quantity=1"
        ).json()["shippingCharge"]

        q2 = client.get(
            "/api/v1/shipping-charge"
            "?warehouseId=1&customerId=1&deliverySpeed=standard&productId=1&quantity=2"
        ).json()["shippingCharge"]

        assert q2 > q1

    def test_invalid_warehouse_id(self, client):
        """Should return 404 for non-existent warehouse."""
        resp = client.get(
            "/api/v1/shipping-charge"
            "?warehouseId=9999&customerId=1&deliverySpeed=standard"
        )
        assert resp.status_code == 404

    def test_invalid_customer_id(self, client):
        """Should return 404 for non-existent customer."""
        resp = client.get(
            "/api/v1/shipping-charge"
            "?warehouseId=1&customerId=9999&deliverySpeed=standard"
        )
        assert resp.status_code == 404

    def test_invalid_delivery_speed(self, client):
        """Should return 422 for unsupported delivery speed."""
        resp = client.get(
            "/api/v1/shipping-charge"
            "?warehouseId=1&customerId=1&deliverySpeed=overnight"
        )
        assert resp.status_code == 422

    def test_missing_required_params(self, client):
        """Should return 422 when required params are missing."""
        resp = client.get("/api/v1/shipping-charge?warehouseId=1")
        assert resp.status_code == 422


class TestShippingChargeCalculateAPI:
    """Test POST /api/v1/shipping-charge/calculate."""

    def test_valid_request(self, client):
        """Should return combined warehouse + shipping info."""
        resp = client.post(
            "/api/v1/shipping-charge/calculate",
            json={
                "sellerId": 1,
                "customerId": 2,
                "productId": 1,
                "deliverySpeed": "standard",
                "quantity": 5,
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "shippingCharge" in data
        assert "nearestWarehouse" in data
        assert "breakdown" in data
        nw = data["nearestWarehouse"]
        assert "warehouseId" in nw
        assert "warehouseName" in nw
        assert "warehouseLocation" in nw
        assert "distanceFromSellerKm" in nw

    def test_express_delivery(self, client):
        """Express combined calculation should work."""
        resp = client.post(
            "/api/v1/shipping-charge/calculate",
            json={
                "sellerId": 2,
                "customerId": 3,
                "productId": 4,
                "deliverySpeed": "express",
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["breakdown"]["deliverySpeed"] == "express"
        assert data["breakdown"]["speedSurcharge"] > 10  # express > flat 10

    def test_invalid_seller(self, client):
        """Should return 404 for non-existent seller."""
        resp = client.post(
            "/api/v1/shipping-charge/calculate",
            json={"sellerId": 9999, "customerId": 1, "deliverySpeed": "standard"},
        )
        assert resp.status_code == 404

    def test_invalid_customer(self, client):
        """Should return 404 for non-existent customer."""
        resp = client.post(
            "/api/v1/shipping-charge/calculate",
            json={"sellerId": 1, "customerId": 9999, "deliverySpeed": "standard"},
        )
        assert resp.status_code == 404

    def test_invalid_delivery_speed_body(self, client):
        """Should return 422 for bad deliverySpeed in body."""
        resp = client.post(
            "/api/v1/shipping-charge/calculate",
            json={"sellerId": 1, "customerId": 1, "deliverySpeed": "same_day"},
        )
        assert resp.status_code == 422

    def test_missing_required_fields(self, client):
        """Should return 422 when required fields are missing."""
        resp = client.post("/api/v1/shipping-charge/calculate", json={})
        assert resp.status_code == 422


class TestHealthEndpoint:
    """Test the health-check endpoint."""

    def test_health(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "healthy"
        assert data["service"] == "ParcelPulse"
