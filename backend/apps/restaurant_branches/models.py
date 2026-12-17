"""Restaurant branch and business hours models."""

from django.db import models

from common.models import SoftDeleteModel, TimeStampedModel


class RestaurantBranch(SoftDeleteModel):
    """Physical branch of a restaurant with location, hours, and closure controls."""

    restaurant = models.ForeignKey(
        "restaurants.Restaurant",
        on_delete=models.CASCADE,
        related_name="branches",
    )
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=40, db_index=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True, default="")
    street_address = models.CharField(max_length=255)
    city = models.CharField(max_length=100, db_index=True)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_primary = models.BooleanField(default=False)
    is_open = models.BooleanField(default=True, db_index=True)
    is_temporarily_closed = models.BooleanField(default=False)
    temporary_closure_reason = models.CharField(max_length=255, blank=True, default="")
    delivery_radius_km = models.DecimalField(max_digits=5, decimal_places=2, default=8.0)

    class Meta:
        db_table = "qb_restaurant_branches"
        unique_together = [("restaurant", "code")]
        ordering = ["-is_primary", "name"]

    def __str__(self):
        return f"{self.restaurant.name} - {self.name}"


class BranchBusinessHour(TimeStampedModel):
    """Day-of-week operating hours for a branch."""

    branch = models.ForeignKey(RestaurantBranch, on_delete=models.CASCADE, related_name="business_hours")
    day_of_week = models.PositiveSmallIntegerField(help_text="0=Monday .. 6=Sunday")
    open_time = models.TimeField()
    close_time = models.TimeField()
    is_closed = models.BooleanField(default=False)

    class Meta:
        db_table = "qb_branch_business_hours"
        unique_together = [("branch", "day_of_week")]
        ordering = ["day_of_week"]
