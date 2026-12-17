from decimal import Decimal

from django.db import models

from common.models import TimeStampedModel


class OrderItem(TimeStampedModel):
    """Snapshot of a food item and its customizations inside a placed order."""

    order = models.ForeignKey("orders.Order", on_delete=models.CASCADE, related_name="items")
    food_item = models.ForeignKey("food_items.FoodItem", on_delete=models.SET_NULL, null=True)
    food_item_name = models.CharField(max_length=150)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    customization_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    selected_options = models.JSONField(default=list, blank=True)
    special_instructions = models.CharField(max_length=255, blank=True, default="")
    line_total = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = "qb_order_items"
        ordering = ["created_at"]
