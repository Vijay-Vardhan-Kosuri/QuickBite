"""Customer profile, delivery addresses, and favorites models."""

from django.conf import settings
from django.db import models

from common.models import SoftDeleteModel, TimeStampedModel


class CustomerProfile(TimeStampedModel):
    """Customer-specific preferences and loyalty metadata."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="customer_profile",
    )
    dietary_preference = models.CharField(
        max_length=20,
        choices=[("ALL", "All"), ("VEG", "Vegetarian"), ("VEGAN", "Vegan"), ("NON_VEG", "Non-Vegetarian")],
        default="ALL",
    )
    loyalty_points = models.PositiveIntegerField(default=0)
    total_orders = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "qb_customer_profiles"


class CustomerAddress(SoftDeleteModel):
    """Saved delivery addresses for customers."""

    class Label(models.TextChoices):
        HOME = "HOME", "Home"
        WORK = "WORK", "Work"
        OTHER = "OTHER", "Other"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="addresses",
    )
    label = models.CharField(max_length=20, choices=Label.choices, default=Label.HOME)
    recipient_name = models.CharField(max_length=120, blank=True, default="")
    recipient_phone = models.CharField(max_length=20, blank=True, default="")
    street_address = models.CharField(max_length=255)
    apartment = models.CharField(max_length=100, blank=True, default="")
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=80, default="India")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    delivery_instructions = models.CharField(max_length=255, blank=True, default="")
    is_default = models.BooleanField(default=False, db_index=True)

    class Meta:
        db_table = "qb_customer_addresses"
        ordering = ["-is_default", "-created_at"]


class FavoriteRestaurant(TimeStampedModel):
    """Customer's favorite restaurants."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favorite_restaurants")
    restaurant = models.ForeignKey("restaurants.Restaurant", on_delete=models.CASCADE, related_name="favorited_by")

    class Meta:
        db_table = "qb_favorite_restaurants"
        unique_together = [("user", "restaurant")]


class FavoriteFoodItem(TimeStampedModel):
    """Customer's favorite food items."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favorite_food_items")
    food_item = models.ForeignKey("food_items.FoodItem", on_delete=models.CASCADE, related_name="favorited_by")

    class Meta:
        db_table = "qb_favorite_food_items"
        unique_together = [("user", "food_item")]
