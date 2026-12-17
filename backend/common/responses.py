"""Standardized API response builders."""

from rest_framework import status
from rest_framework.response import Response


def success_response(data=None, message="OK", status_code=status.HTTP_200_OK):
    """Return a consistent success JSON response."""
    payload = {"success": True, "message": message}
    if data is not None:
        payload["data"] = data
    return Response(payload, status=status_code)


def error_response(message="Error", code="error", details=None, status_code=status.HTTP_400_BAD_REQUEST):
    """Return a consistent error JSON response."""
    return Response(
        {
            "success": False,
            "error": {
                "code": code,
                "message": message,
                "details": details,
            },
        },
        status=status_code,
    )
