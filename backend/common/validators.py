"""Domain validators for QuickBite models and serializers."""

import re
from decimal import Decimal

from django.core.exceptions import ValidationError

PHONE_REGEX = re.compile(r"^\+?[1-9]\d{7,14}$")
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_DOC_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}
MAX_UPLOAD_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


def validate_phone_number(value: str):
    """Ensure phone numbers follow E.164-like format."""
    if value and not PHONE_REGEX.match(value):
        raise ValidationError("Phone number must be 8-15 digits and may start with '+'.")


def validate_non_negative_decimal(value: Decimal):
    """Ensure monetary or quantity decimals are >= 0."""
    if value is not None and value < Decimal("0.00"):
        raise ValidationError("Value cannot be negative.")


def validate_positive_decimal(value: Decimal):
    """Ensure monetary values that must be > 0."""
    if value is not None and value <= Decimal("0.00"):
        raise ValidationError("Value must be greater than zero.")


def validate_coordinates(latitude, longitude):
    """Validate geographic coordinates."""
    if latitude is not None and (latitude < -90 or latitude > 90):
        raise ValidationError("Latitude must be between -90 and 90.")
    if longitude is not None and (longitude < -180 or longitude > 180):
        raise ValidationError("Longitude must be between -180 and 180.")


def validate_uploaded_file(file_obj, allowed_extensions=ALLOWED_IMAGE_EXTENSIONS):
    """Validate file size and extension to prevent unsafe uploads."""
    if not file_obj:
        return
    if file_obj.size > MAX_UPLOAD_SIZE_BYTES:
        raise ValidationError("File size exceeds the 5 MB limit.")
    name = file_obj.name.lower()
    if not any(name.endswith(ext) for ext in allowed_extensions):
        raise ValidationError(f"Unsupported file extension. Allowed: {', '.join(sorted(allowed_extensions))}")
