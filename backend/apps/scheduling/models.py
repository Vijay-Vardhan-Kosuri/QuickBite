"""Staff shift scheduling models."""

from django.conf import settings
from django.db import models

from common.models import TimeStampedModel


class StaffShift(TimeStampedModel):
    class RoleType(models.TextChoices):
        KITCHEN = "KITCHEN", "Kitchen"
        RESTAURANT = "RESTAURANT", "Restaurant Floor"
        DELIVERY = "DELIVERY", "Delivery"

    class Status(models.TextChoices):
        SCHEDULED = "SCHEDULED", "Scheduled"
        ACTIVE = "ACTIVE", "Active"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    restaurant = models.ForeignKey(
        "restaurants.Restaurant", on_delete=models.CASCADE, null=True, blank=True, related_name="shifts"
    )
    branch = models.ForeignKey("restaurant_branches.RestaurantBranch", on_delete=models.SET_NULL, null=True, blank=True)
    staff_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="shifts")
    shift_date = models.DateField(db_index=True)
    start_time = models.TimeField()
    end_time = models.TimeField()
    role_type = models.CharField(max_length=20, choices=RoleType.choices, default=RoleType.KITCHEN)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "qb_staff_shifts"
        ordering = ["-shift_date", "start_time"]
