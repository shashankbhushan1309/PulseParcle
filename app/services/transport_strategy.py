"""
Strategy Pattern — Transport Rate Calculation.

Each transport mode (MiniVan, Truck, Aeroplane) is a concrete strategy
implementing a common interface. A factory selects the correct strategy
based on the distance to be shipped.

Rate table:
  - MiniVan   :  0 – 100 km  → ₹3 / km / kg
  - Truck     : 100 – 500 km → ₹2 / km / kg
  - Aeroplane : 500+ km      → ₹1 / km / kg
"""

from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Abstract Strategy
# ---------------------------------------------------------------------------

class TransportStrategy(ABC):
    """Interface for transport-mode shipping cost strategies."""

    @property
    @abstractmethod
    def mode_name(self) -> str:
        """Human-readable name of the transport mode."""
        ...

    @property
    @abstractmethod
    def rate_per_km_per_kg(self) -> float:
        """Rate in ₹ per km per kg."""
        ...

    def calculate_cost(self, distance_km: float, weight_kg: float) -> float:
        """
        Compute base shipping cost.

        Args:
            distance_km: Distance between warehouse and customer.
            weight_kg:   Total weight of the shipment.

        Returns:
            Cost in ₹ (rounded to 2 decimals).
        """
        return round(distance_km * self.rate_per_km_per_kg * weight_kg, 2)


# ---------------------------------------------------------------------------
# Concrete Strategies
# ---------------------------------------------------------------------------

class MiniVanStrategy(TransportStrategy):
    """Short-distance delivery (0 – 100 km) at ₹3/km/kg."""

    @property
    def mode_name(self) -> str:
        return "MiniVan"

    @property
    def rate_per_km_per_kg(self) -> float:
        return 3.0


class TruckStrategy(TransportStrategy):
    """Medium-distance delivery (100 – 500 km) at ₹2/km/kg."""

    @property
    def mode_name(self) -> str:
        return "Truck"

    @property
    def rate_per_km_per_kg(self) -> float:
        return 2.0


class AeroplaneStrategy(TransportStrategy):
    """Long-distance delivery (500+ km) at ₹1/km/kg."""

    @property
    def mode_name(self) -> str:
        return "Aeroplane"

    @property
    def rate_per_km_per_kg(self) -> float:
        return 1.0


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------

class TransportStrategyFactory:
    """
    Factory that selects the appropriate TransportStrategy
    based on the shipping distance.
    """

    @staticmethod
    def get_strategy(distance_km: float) -> TransportStrategy:
        """
        Return the correct transport strategy for the given distance.

        Args:
            distance_km: Shipping distance in kilometres.

        Returns:
            A concrete TransportStrategy instance.
        """
        if distance_km < 0:
            raise ValueError("Distance cannot be negative.")
        if distance_km <= 100:
            return MiniVanStrategy()
        elif distance_km <= 500:
            return TruckStrategy()
        else:
            return AeroplaneStrategy()
