"""
Unit tests for Transport Strategy pattern and Factory.
"""

import pytest
from app.services.transport_strategy import (
    MiniVanStrategy,
    TruckStrategy,
    AeroplaneStrategy,
    TransportStrategyFactory,
)


class TestTransportStrategies:
    """Test individual transport strategy cost calculations."""

    def test_minivan_cost(self):
        """MiniVan: 50 km × 3 ₹/km/kg × 2 kg = 300."""
        strategy = MiniVanStrategy()
        assert strategy.calculate_cost(50, 2) == 300.0
        assert strategy.mode_name == "MiniVan"
        assert strategy.rate_per_km_per_kg == 3.0

    def test_truck_cost(self):
        """Truck: 200 km × 2 ₹/km/kg × 5 kg = 2000."""
        strategy = TruckStrategy()
        assert strategy.calculate_cost(200, 5) == 2000.0
        assert strategy.mode_name == "Truck"
        assert strategy.rate_per_km_per_kg == 2.0

    def test_aeroplane_cost(self):
        """Aeroplane: 800 km × 1 ₹/km/kg × 10 kg = 8000."""
        strategy = AeroplaneStrategy()
        assert strategy.calculate_cost(800, 10) == 8000.0
        assert strategy.mode_name == "Aeroplane"
        assert strategy.rate_per_km_per_kg == 1.0

    def test_zero_distance(self):
        """Zero distance should yield zero cost."""
        assert MiniVanStrategy().calculate_cost(0, 5) == 0.0

    def test_zero_weight(self):
        """Zero weight should yield zero cost."""
        assert TruckStrategy().calculate_cost(100, 0) == 0.0


class TestTransportStrategyFactory:
    """Test factory method selects correct strategy by distance."""

    def test_short_distance_returns_minivan(self):
        strategy = TransportStrategyFactory.get_strategy(50)
        assert isinstance(strategy, MiniVanStrategy)

    def test_boundary_100_returns_minivan(self):
        """100 km is the upper boundary for MiniVan."""
        strategy = TransportStrategyFactory.get_strategy(100)
        assert isinstance(strategy, MiniVanStrategy)

    def test_medium_distance_returns_truck(self):
        strategy = TransportStrategyFactory.get_strategy(250)
        assert isinstance(strategy, TruckStrategy)

    def test_boundary_101_returns_truck(self):
        strategy = TransportStrategyFactory.get_strategy(101)
        assert isinstance(strategy, TruckStrategy)

    def test_boundary_500_returns_truck(self):
        strategy = TransportStrategyFactory.get_strategy(500)
        assert isinstance(strategy, TruckStrategy)

    def test_long_distance_returns_aeroplane(self):
        strategy = TransportStrategyFactory.get_strategy(501)
        assert isinstance(strategy, AeroplaneStrategy)

    def test_very_long_distance_returns_aeroplane(self):
        strategy = TransportStrategyFactory.get_strategy(2000)
        assert isinstance(strategy, AeroplaneStrategy)

    def test_zero_distance_returns_minivan(self):
        strategy = TransportStrategyFactory.get_strategy(0)
        assert isinstance(strategy, MiniVanStrategy)

    def test_negative_distance_raises(self):
        with pytest.raises(ValueError, match="negative"):
            TransportStrategyFactory.get_strategy(-10)
