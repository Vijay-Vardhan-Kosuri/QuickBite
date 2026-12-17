"""Inventory items and stock transaction models."""

from decimal import Decimal

from django.conf import settings
from django.db import models

from common.models import TimeStampedModel


class InventoryItem(TimeStampedModel):
    restaurant = models.ForeignKey("restaurants.Restaurant", on_delete=models.CASCADE, related_name="inventory_items")
    branch = models.ForeignKey(
        "restaurant_branches.RestaurantBranch",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="inventory_items",
    )
    food_item = models.ForeignKey(
        "food_items.FoodItem",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="inventory_links",
    )
    ingredient_name = models.CharField(max_length=150)
    sku = models.CharField(max_length=60, db_index=True)
    unit = models.CharField(max_length=30, default="units")
    current_stock = models.DecimalField(max_digits=12, decimal_places=3, default=Decimal("0.000"))
    low_stock_threshold = models.DecimalField(max_digits=12, decimal_places=3, default=Decimal("10.000"))
    reorder_quantity = models.DecimalField(max_digits=12, decimal_places=3, default=Decimal("50.000"))
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "qb_inventory_items"
        unique_together = [("restaurant", "sku")]
        ordering = ["ingredient_name"]

    @property
    def is_low_stock(self) -> bool:
        return self.current_stock <= self.low_stock_threshold


class InventoryTransaction(TimeStampedModel):
    class TransactionType(models.TextChoices):
        RESTOCK = "RESTOCK", "Restock"
        DEDUCTION = "DEDUCTION", "Order Deduction"
        ADJUSTMENT = "ADJUSTMENT", "Manual Adjustment"
        WASTE = "WASTE", "Waste / Spoilage"

    inventory_item = models.ForeignKey(InventoryItem, on_delete=models.CASCADE, related_name="transactions")
    transaction_type = models.CharField(max_length=20, choices=TransactionType.choices)
    quantity_delta = models.DecimalField(max_digits=12, decimal_places=3)
    previous_stock = models.DecimalField(max_digits=12, decimal_places=3)
    new_stock = models.DecimalField(max_digits=12, decimal_places=3)
    reference_order_id = models.UUIDField(null=True, blank=True)
    performed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "qb_inventory_transactions"
        ordering = ["-created_at"]
