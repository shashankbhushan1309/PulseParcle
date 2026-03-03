"""
Integration tests for the Warehouse API endpoints.
"""

import pytest


class TestNearestWarehouseAPI:
    """Test GET /api/v1/warehouse/nearest."""

    def test_valid_request(self, client):
        """Should return the nearest warehouse with distance."""
        resp = client.get("/api/v1/warehouse/nearest?sellerId=1&productId=1")
        assert resp.status_code == 200
        data = resp.json()
        assert "warehouseId" in data
        assert "warehouseName" in data
        assert "warehouseLocation" in data
        assert "distanceKm" in data
        assert data["distanceKm"] >= 0

    def test_nearest_to_bangalore_seller(self, client):
        """Seller 1 is in Bangalore — nearest warehouse should be BLR_Warehouse (id=1)."""
        resp = client.get("/api/v1/warehouse/nearest?sellerId=1&productId=1")
        assert resp.status_code == 200
        data = resp.json()
        assert data["warehouseName"] == "BLR_Warehouse"

    def test_nearest_to_hyderabad_seller(self, client):
        """Seller 2 is in Hyderabad — nearest warehouse should be HYD_Warehouse (id=4)."""
        resp = client.get("/api/v1/warehouse/nearest?sellerId=2&productId=4")
        assert resp.status_code == 200
        data = resp.json()
        assert data["warehouseName"] == "HYD_Warehouse"

    def test_invalid_seller_id(self, client):
        """Should return 404 for non-existent seller."""
        resp = client.get("/api/v1/warehouse/nearest?sellerId=9999&productId=1")
        assert resp.status_code == 404
        assert "Seller" in resp.json()["detail"]

    def test_invalid_product_id(self, client):
        """Should return 404 for non-existent product."""
        resp = client.get("/api/v1/warehouse/nearest?sellerId=1&productId=9999")
        assert resp.status_code == 404
        assert "Product" in resp.json()["detail"]

    def test_missing_seller_param(self, client):
        """Should return 422 when sellerId is missing."""
        resp = client.get("/api/v1/warehouse/nearest?productId=1")
        assert resp.status_code == 422

    def test_missing_product_param(self, client):
        """Should return 422 when productId is missing."""
        resp = client.get("/api/v1/warehouse/nearest?sellerId=1")
        assert resp.status_code == 422

    def test_zero_seller_id(self, client):
        """sellerId must be > 0."""
        resp = client.get("/api/v1/warehouse/nearest?sellerId=0&productId=1")
        assert resp.status_code == 422
