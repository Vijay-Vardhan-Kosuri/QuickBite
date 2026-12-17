from django.conf import settings
from django.db import models

from common.models import TimeStampedModel


class Complaint(TimeStampedModel):
    class Category(models.TextChoices):
        MISSING_ITEM = "MISSING_ITEM", "Missing Food Item"
        INCORRECT_ORDER = "INCORRECT_ORDER", "Incorrect Order"
        LATE_DELIVERY = "LATE_DELIVERY", "Late Delivery"
        PAYMENT_ISSUE = "PAYMENT_ISSUE", "Payment Issue"
        QUALITY = "QUALITY", "Food Quality"
        OTHER = "OTHER", "Other"

    class Status(models.TextChoices):
        SUBMITTED = "SUBMITTED", "Submitted"
        INVESTIGATING = "INVESTIGATING", "Investigating"
        ESCALATED = "ESCALATED", "Escalated"
        RESOLVED = "RESOLVED", "Resolved"
        DISMISSED = "DISMISSED", "Dismissed"

    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="complaints")
    order = models.ForeignKey("orders.Order", on_delete=models.CASCADE, related_name="complaints")
    support_ticket = models.OneToOneField(
        "customer_support.SupportTicket",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="complaint",
    )
    category = models.CharField(max_length=30, choices=Category.choices, default=Category.OTHER)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SUBMITTED, db_index=True)
    resolution_notes = models.TextField(blank=True, default="")
    handled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="handled_complaints",
    )

    class Meta:
        db_table = "qb_complaints"
        ordering = ["-created_at"]
