"""Standardized exceptions and DRF exception handler."""

import logging

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger("quickbite.exceptions")


class QuickBiteError(APIException):
    """Base domain exception for QuickBite."""

    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "A domain error occurred."
    default_code = "quickbite_error"


class BusinessRuleViolation(QuickBiteError):
    """Raised when an operation violates a business rule."""

    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    default_detail = "Operation violates business rules."
    default_code = "business_rule_violation"


class StateTransitionError(BusinessRuleViolation):
    """Raised on invalid state machine transitions (e.g., orders, refunds)."""

    default_detail = "Invalid status transition requested."
    default_code = "invalid_state_transition"


class ResourceOwnershipError(APIException):
    """Raised when a user attempts to access a resource outside their ownership."""

    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "You do not have permission to access this resource."
    default_code = "resource_ownership_denied"


def custom_exception_handler(exc, context):
    """Format all API errors into a consistent JSON envelope."""
    if isinstance(exc, DjangoValidationError):
        exc = QuickBiteError(detail=exc.messages)

    response = exception_handler(exc, context)

    if response is None:
        if isinstance(exc, IntegrityError):
            logger.warning("Database integrity error: %s", str(exc))
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "integrity_error",
                        "message": "A database constraint was violated (possible duplicate record).",
                        "details": None,
                    },
                },
                status=status.HTTP_409_CONFLICT,
            )
        logger.exception("Unhandled exception in API view: %s", str(exc))
        return Response(
            {
                "success": False,
                "error": {
                    "code": "internal_server_error",
                    "message": "An unexpected server error occurred.",
                    "details": None,
                },
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    error_code = getattr(exc, "default_code", "api_error")
    detail = response.data
    message = "Request failed."
    if isinstance(detail, dict) and "detail" in detail:
        message = str(detail["detail"])
    elif isinstance(detail, list) and detail:
        message = str(detail[0])
    elif isinstance(detail, str):
        message = detail

    response.data = {
        "success": False,
        "error": {
            "code": error_code,
            "message": message,
            "details": detail,
        },
    }
    return response
