"""Inventory stock adjustment service with atomic row locking."""

from decimal import Decimal

from django.db import transaction

from apps.restaurants.services import RestaurantService
from common.exceptions import BusinessRuleViolation

from .models import InventoryItem, InventoryTransaction


class InventoryService:
    @staticmethod
    @transaction.atomic
    def adjust_stock(
        inventory_item_id,
        transaction_type: str,
        quantity_delta: Decimal,
        actor=None,
        reference_order_id=None,
        notes: str = "",
    ) -> InventoryItem:
        item = InventoryItem.objects.select_for_update().select_related("restaurant").get(id=inventory_item_id)
        if actor:
            RestaurantService.assert_restaurant_access(actor, item.restaurant)

        previous_stock = item.current_stock
        new_stock = previous_stock + Decimal(quantity_delta)
        if new_stock < Decimal("0.000"):
            raise BusinessRuleViolation(
                f"Insufficient stock for {item.ingredient_name}. Available: {previous_stock} {item.unit}"
            )

        item.current_stock = new_stock
        item.save(update_fields=["current_stock", "updated_at"])

        InventoryTransaction.objects.create(
            inventory_item=item,
            transaction_type=transaction_type,
            quantity_delta=Decimal(quantity_delta),
            previous_stock=previous_stock,
            new_stock=new_stock,
            reference_order_id=reference_order_id,
            performed_by=actor if actor and getattr(actor, "is_authenticated", False) else None,
            notes=notes,
        )
        return item
