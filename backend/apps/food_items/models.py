"""Food item and food image models."""

from decimal import Decimal

from django.db import models

from common.models import SoftDeleteModel, TimeStampedModel
from common.validators import validate_non_negative_decimal, validate_positive_decimal


class FoodItem(SoftDeleteModel):
    """Menu dish/item with dietary metadata, pricing, and availability."""

    class DietaryType(models.TextChoices):
        VEG = "VEG", "Vegetarian"
        NON_VEG = "NON_VEG", "Non-Vegetarian"
        VEGAN = "VEGAN", "Vegan"
        EGG = "EGG", "Contains Egg"

    class SpiceLevel(models.TextChoices):
        MILD = "MILD", "Mild"
        MEDIUM = "MEDIUM", "Medium"
        HOT = "HOT", "Hot"
        EXTRA_HOT = "EXTRA_HOT", "Extra Hot"

    restaurant = models.ForeignKey("restaurants.Restaurant", on_delete=models.CASCADE, related_name="food_items")
    category = models.ForeignKey(
        "food_categories.FoodCategory",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="items",
    )
    name = models.CharField(max_length=150, db_index=True)
    slug = models.SlugField(max_length=170, db_index=True)
    description = models.TextField(blank=True, default="")
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[validate_positive_decimal])
    discounted_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[validate_non_negative_decimal],
    )
    dietary_type = models.CharField(max_length=20, choices=DietaryType.choices, default=DietaryType.VEG, db_index=True)
    spice_level = models.CharField(max_length=20, choices=SpiceLevel.choices, default=SpiceLevel.MEDIUM)
    prep_time_minutes = models.PositiveIntegerField(default=15)
    calories = models.PositiveIntegerField(null=True, blank=True)
    is_available = models.BooleanField(default=True, db_index=True)
    is_featured = models.BooleanField(default=False, db_index=True)
    image_url = models.URLField(blank=True, default="")

    class Meta:
        db_table = "qb_food_items"
        unique_together = [("restaurant", "slug")]
        ordering = ["-is_featured", "name"]
        indexes = [
            models.Index(fields=["restaurant", "is_available", "dietary_type"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.restaurant.name})"

    @property
    def effective_price(self) -> Decimal:
        if self.discounted_price is not None and self.discounted_price < self.price:
            return self.discounted_price
        return self.price


class FoodImage(TimeStampedModel):
    """Additional gallery images for food items."""

    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE, related_name="images")
    image_url = models.URLField()
    alt_text = models.CharField(max_length=150, blank=True, default="")
    is_primary = models.BooleanField(default=False)

    class Meta:
        db_table = "qb_food_images"
