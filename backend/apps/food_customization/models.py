from decimal import Decimal

from django.db import models

from common.models import TimeStampedModel
from common.validators import validate_non_negative_decimal


class CustomizationGroup(TimeStampedModel):
    """Customization group for a food item (e.g., Size, Toppings, Crust)."""

    class SelectionType(models.TextChoices):
        SINGLE = "SINGLE", "Single Selection"
        MULTIPLE = "MULTIPLE", "Multiple Selection"

    food_item = models.ForeignKey(
        "food_items.FoodItem",
        on_delete=models.CASCADE,
        related_name="customization_groups",
    )
    name = models.CharField(max_length=100)
    selection_type = models.CharField(max_length=20, choices=SelectionType.choices, default=SelectionType.SINGLE)
    is_required = models.BooleanField(default=False)
    min_selections = models.PositiveSmallIntegerField(default=0)
    max_selections = models.PositiveSmallIntegerField(default=1)

    class Meta:
        db_table = "qb_customization_groups"

    def __str__(self):
        return f"{self.food_item.name} - {self.name}"


class CustomizationOption(TimeStampedModel):
    """Individual option inside a customization group."""

    group = models.ForeignKey(CustomizationGroup, on_delete=models.CASCADE, related_name="options")
    name = models.CharField(max_length=100)
    additional_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[validate_non_negative_decimal],
    )
    is_veg = models.BooleanField(default=True)
    is_available = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "qb_customization_options"
        ordering = ["display_order", "name"]

    def __str__(self):
        return f"{self.name} (+{self.additional_price})"
