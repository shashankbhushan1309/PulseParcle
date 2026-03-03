"""
Custom exception classes and global FastAPI exception handlers.

Provides structured JSON error responses for all failure modes:
  - 400  Invalid / missing parameters
  - 404  Entity not found, no warehouse available
  - 500  Unexpected server errors
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


# ---------------------------------------------------------------------------
# Custom Exception Classes
# ---------------------------------------------------------------------------

class ParcelPulseException(Exception):
    """Base exception for ParcelPulse application."""

    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class EntityNotFoundException(ParcelPulseException):
    """Raised when a requested entity (Customer, Seller, etc.) is not found."""

    def __init__(self, entity_type: str, entity_id: int):
        super().__init__(
            message=f"{entity_type} with ID {entity_id} not found.",
            status_code=404,
        )


class InvalidParameterException(ParcelPulseException):
    """Raised when a request parameter is invalid or missing."""

    def __init__(self, detail: str):
        super().__init__(message=detail, status_code=400)


class NoWarehouseAvailableException(ParcelPulseException):
    """Raised when no active warehouse is found in the system."""

    def __init__(self):
        super().__init__(
            message="No active warehouses are currently available.",
            status_code=404,
        )


class UnsupportedDeliverySpeedException(ParcelPulseException):
    """Raised when the delivery speed is not 'standard' or 'express'."""

    def __init__(self, speed: str):
        super().__init__(
            message=f"Unsupported delivery speed: '{speed}'. Must be 'standard' or 'express'.",
            status_code=400,
        )


# ---------------------------------------------------------------------------
# Global Exception Handlers — registered on the FastAPI app
# ---------------------------------------------------------------------------

def register_exception_handlers(app: FastAPI) -> None:
    """Attach all custom exception handlers to the FastAPI application."""

    @app.exception_handler(ParcelPulseException)
    async def parcelpulse_exception_handler(
        request: Request, exc: ParcelPulseException
    ):
        """Handle all ParcelPulse-specific exceptions."""
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": type(exc).__name__,
                "detail": exc.message,
                "status_code": exc.status_code,
            },
        )

    @app.exception_handler(ValueError)
    async def value_error_handler(request: Request, exc: ValueError):
        """Handle generic value errors (bad conversions, etc.)."""
        return JSONResponse(
            status_code=400,
            content={
                "error": "ValueError",
                "detail": str(exc),
                "status_code": 400,
            },
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        """Catch-all handler for unexpected server errors."""
        return JSONResponse(
            status_code=500,
            content={
                "error": "InternalServerError",
                "detail": "An unexpected error occurred. Please try again later.",
                "status_code": 500,
            },
        )
