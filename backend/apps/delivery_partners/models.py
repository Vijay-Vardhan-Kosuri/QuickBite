from decimal import Decimal

from django.conf import settings
from django.db import models

from common.models import TimeStampedModel


class DeliveryPartnerProfile(TimeStampedModel):
    class VehicleType(models.TextChoices):
        BIKE = "BIKE", "Motorcycle"
        SCOOTER = "SCOOTER", "Scooter"
        BICYCLE = "BICYCLE", "Bicycle"
        CAR = "CAR", "Car"

    class VerificationStatus(models.TextChoices):
        PENDING = "PENDING", "Pending"
        VERIFIED = "VERIFIED", "Verified"
        REJECTED = "REJECTED", "Rejected"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="delivery_profile")
    vehicle_type = models.CharField(max_length=20, choices=VehicleType.choices, default=VehicleType.BIKE)
    vehicle_number = models.CharField(max_length=30, blank=True, default="")
    license_number = models.CharField(max_length=50, blank=True, default="")
    verification_status = models.CharField(
        max_length=20, choices=VerificationStatus.choices, default=VerificationStatus.PENDING, db_index=True
    )
    is_online = models.BooleanField(default=False, db_index=True)
    is_available = models.BooleanField(default=True, db_index=True)
    current_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    current_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    total_deliveries = models.PositiveIntegerField(default=0)
    total_earnings = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=Decimal("5.00"))

    class Meta:
        db_table = "qb_delivery_partner_profiles"


class DeliveryEarning(TimeStampedModel):
    partner = models.ForeignKey(DeliveryPartnerProfile, on_delete=models.CASCADE, related_name="earnings")
    order = models.OneToOneField("orders.Order", on_delete=models.CASCADE, related_name="delivery_earning")
    base_fee = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("35.00"))
    distance_bonus = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("10.00"))
    incentive_bonus = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    total_earning = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        db_table = "qb_delivery_earnings"
        ordering = ["-created_at"]
