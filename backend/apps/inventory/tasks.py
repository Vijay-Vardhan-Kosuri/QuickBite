"""Celery tasks for inventory low-stock monitoring."""

from celery import shared_task
from django.db.models import F

from .models import InventoryItem


@shared_task(name="inventory.tasks.check_low_stock_alerts")
def check_low_stock_alerts():
    low_items = InventoryItem.objects.filter(
        is_active=True,
        current_stock__lte=F("low_stock_threshold"),
    ).select_related("restaurant")
    return [
        {
            "id": str(i.id),
            "restaurant": i.restaurant.name,
            "ingredient": i.ingredient_name,
            "current_stock": str(i.current_stock),
        }
        for i in low_items
    ]
