"""Payment transaction models (PCI-compliant: no raw card/CVV storage)."""

from django.conf import settings
from django.db import models

from common.models import TimeStampedModel


class Payment(TimeStampedModel):
    class Status(models.TextChoices):
        INITIATED = "INITIATED", "Initiated"
        PENDING = "PENDING", "Pending"
        SUCCESS = "SUCCESS", "Success"
        FAILED = "FAILED", "Failed"
        REFUND_PENDING = "REFUND_PENDING", "Refund Pending"
        PARTIALLY_REFUNDED = "PARTIALLY_REFUNDED", "Partially Refunded"
        REFUNDED = "REFUNDED", "Refunded"

    class Method(models.TextChoices):
        UPI = "UPI", "UPI"
        DEBIT_CARD = "DEBIT_CARD", "Debit Card"
        CREDIT_CARD = "CREDIT_CARD", "Credit Card"
        NET_BANKING = "NET_BANKING", "Net Banking"
        COD = "COD", "Cash on Delivery"
        WALLET = "WALLET", "Wallet"

    order = models.ForeignKey("orders.Order", on_delete=models.PROTECT, related_name="payments")
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default="INR")
    payment_method = models.CharField(max_length=30, choices=Method.choices, default=Method.UPI)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.INITIATED, db_index=True)
    idempotency_key = models.CharField(max_length=120, unique=True, db_index=True)
    gateway_transaction_id = models.CharField(max_length=120, blank=True, default="", db_index=True)
    masked_account = models.CharField(max_length=40, blank=True, default="")
    failure_reason = models.TextField(blank=True, default="")
    gateway_response = models.JSONField(default=dict, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "qb_payments"
        ordering = ["-created_at"]
