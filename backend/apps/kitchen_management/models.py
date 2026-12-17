from django.conf import settings
from django.db import models

from common.models import TimeStampedModel


class KitchenTicket(TimeStampedModel):
    class Priority(models.TextChoices):
        NORMAL = "NORMAL", "Normal"
        HIGH = "HIGH", "High"
        URGENT = "URGENT", "Urgent"

    class Status(models.TextChoices):
        NEW = "NEW", "New"
        PREPARING = "PREPARING", "Preparing"
        READY = "READY", "Ready for Pickup"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    order = models.OneToOneField("orders.Order", on_delete=models.CASCADE, related_name="kitchen_ticket")
    restaurant = models.ForeignKey("restaurants.Restaurant", on_delete=models.CASCADE, related_name="kitchen_tickets")
    branch = models.ForeignKey(
        "restaurant_branches.RestaurantBranch",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    ticket_number = models.CharField(max_length=30, unique=True, db_index=True)
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.NORMAL)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW, db_index=True)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_kitchen_tickets",
    )
    estimated_prep_minutes = models.PositiveIntegerField(default=20)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "qb_kitchen_tickets"
        ordering = ["-priority", "created_at"]


class KitchenPrepTask(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        DONE = "DONE", "Done"

    ticket = models.ForeignKey(KitchenTicket, on_delete=models.CASCADE, related_name="tasks")
    order_item = models.ForeignKey("order_items.OrderItem", on_delete=models.CASCADE)
    food_item_name = models.CharField(max_length=150)
    quantity = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="kitchen_prep_tasks",
    )

    class Meta:
        db_table = "qb_kitchen_prep_tasks"
