"""
Factory Pattern — Delivery Speed Surcharge Calculation.

Each delivery speed (Standard, Express) is a concrete calculator
implementing a common interface. A factory returns the correct one.

Surcharge table:
  - Standard : flat ₹10
  - Express  : ₹10 + ₹1.2 × weight_kg
"""

from abc import ABC, abstractmethod
from app.exceptions.handlers import UnsupportedDeliverySpeedException


# ---------------------------------------------------------------------------
# Abstract Calculator
# ---------------------------------------------------------------------------

class DeliverySpeedCalculator(ABC):
    """Interface for delivery-speed surcharge calculators."""

    @property
    @abstractmethod
    def speed_name(self) -> str:
        """Human-readable name of the delivery speed."""
        ...

    @abstractmethod
    def calculate_surcharge(self, weight_kg: float) -> float:
        """
        Compute the surcharge for this delivery speed.

        Args:
            weight_kg: Total weight of the shipment.

        Returns:
            Surcharge amount in ₹.
        """
        ...


# ---------------------------------------------------------------------------
# Concrete Calculators
# ---------------------------------------------------------------------------

class StandardDeliveryCalculator(DeliverySpeedCalculator):
    """Standard delivery — flat ₹10 courier charge."""

    @property
    def speed_name(self) -> str:
        return "standard"

    def calculate_surcharge(self, weight_kg: float) -> float:
        return 10.0


class ExpressDeliveryCalculator(DeliverySpeedCalculator):
    """Express delivery — ₹10 + ₹1.2 per kg extra."""

    @property
    def speed_name(self) -> str:
        return "express"

    def calculate_surcharge(self, weight_kg: float) -> float:
        return round(10.0 + 1.2 * weight_kg, 2)


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------

class DeliverySpeedFactory:
    """
    Factory that returns the appropriate DeliverySpeedCalculator
    based on the speed string.
    """

    _calculators = {
        "standard": StandardDeliveryCalculator,
        "express": ExpressDeliveryCalculator,
    }

    @classmethod
    def get_calculator(cls, speed: str) -> DeliverySpeedCalculator:
        """
        Return the delivery-speed calculator for the given speed.

        Args:
            speed: 'standard' or 'express' (case-insensitive).

        Returns:
            A concrete DeliverySpeedCalculator instance.

        Raises:
            UnsupportedDeliverySpeedException: If speed is not recognised.
        """
        calculator_cls = cls._calculators.get(speed.lower())
        if calculator_cls is None:
            raise UnsupportedDeliverySpeedException(speed)
        return calculator_cls()
