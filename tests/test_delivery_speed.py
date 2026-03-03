"""
Unit tests for Delivery Speed Factory pattern.
"""

import pytest
from app.services.delivery_speed import (
    StandardDeliveryCalculator,
    ExpressDeliveryCalculator,
    DeliverySpeedFactory,
)
from app.exceptions.handlers import UnsupportedDeliverySpeedException


class TestDeliverySpeedCalculators:
    """Test individual delivery speed surcharge calculations."""

    def test_standard_surcharge(self):
        """Standard delivery → flat ₹10 regardless of weight."""
        calc = StandardDeliveryCalculator()
        assert calc.calculate_surcharge(1) == 10.0
        assert calc.calculate_surcharge(100) == 10.0
        assert calc.speed_name == "standard"

    def test_express_surcharge(self):
        """Express delivery → ₹10 + ₹1.2 × weight."""
        calc = ExpressDeliveryCalculator()
        assert calc.calculate_surcharge(10) == 22.0  # 10 + 12
        assert calc.calculate_surcharge(0) == 10.0   # 10 + 0
        assert calc.calculate_surcharge(5) == 16.0    # 10 + 6
        assert calc.speed_name == "express"

    def test_express_rounding(self):
        """Verify rounding on fractional weights."""
        calc = ExpressDeliveryCalculator()
        # 10 + 1.2 × 0.5 = 10.60
        assert calc.calculate_surcharge(0.5) == 10.6


class TestDeliverySpeedFactory:
    """Test factory returns correct calculator."""

    def test_standard_lowercase(self):
        calc = DeliverySpeedFactory.get_calculator("standard")
        assert isinstance(calc, StandardDeliveryCalculator)

    def test_express_lowercase(self):
        calc = DeliverySpeedFactory.get_calculator("express")
        assert isinstance(calc, ExpressDeliveryCalculator)

    def test_case_insensitive(self):
        calc = DeliverySpeedFactory.get_calculator("EXPRESS")
        assert isinstance(calc, ExpressDeliveryCalculator)

    def test_unsupported_speed_raises(self):
        with pytest.raises(UnsupportedDeliverySpeedException):
            DeliverySpeedFactory.get_calculator("overnight")

    def test_empty_string_raises(self):
        with pytest.raises(UnsupportedDeliverySpeedException):
            DeliverySpeedFactory.get_calculator("")
