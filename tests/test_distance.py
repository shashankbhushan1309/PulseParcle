"""
Unit tests for the Haversine distance utility.
"""

import pytest
from app.utils.distance import haversine_distance


class TestHaversineDistance:
    """Validate Haversine formula against known distances."""

    def test_same_point_returns_zero(self):
        """Distance from a point to itself should be 0."""
        assert haversine_distance(12.9716, 77.5946, 12.9716, 77.5946) == 0.0

    def test_bangalore_to_mumbai(self):
        """Bangalore → Mumbai ≈ 845 km (allow ±50 km tolerance)."""
        dist = haversine_distance(12.9716, 77.5946, 19.0760, 72.8777)
        assert 800 < dist < 900, f"Expected ~845 km, got {dist}"

    def test_delhi_to_chennai(self):
        """Delhi → Chennai ≈ 1760 km (allow ±100 km tolerance)."""
        dist = haversine_distance(28.6139, 77.2090, 13.0827, 80.2707)
        assert 1650 < dist < 1850, f"Expected ~1760 km, got {dist}"

    def test_short_distance(self):
        """Two nearby points should yield a small distance."""
        # Two points ~1 km apart in Bangalore
        dist = haversine_distance(12.9716, 77.5946, 12.9806, 77.5946)
        assert 0.5 < dist < 1.5, f"Expected ~1 km, got {dist}"

    def test_negative_coordinates(self):
        """Should handle negative lat/lng (southern/western hemispheres)."""
        dist = haversine_distance(-33.8688, 151.2093, -37.8136, 144.9631)
        assert dist > 0

    def test_antipodal_points(self):
        """Diametrically opposite points ≈ 20,000 km."""
        dist = haversine_distance(0, 0, 0, 180)
        assert 19900 < dist < 20100, f"Expected ~20015 km, got {dist}"

    def test_symmetry(self):
        """Distance A→B should equal B→A."""
        d1 = haversine_distance(12.9716, 77.5946, 28.6139, 77.2090)
        d2 = haversine_distance(28.6139, 77.2090, 12.9716, 77.5946)
        assert d1 == d2
