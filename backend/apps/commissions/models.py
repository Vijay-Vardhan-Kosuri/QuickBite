from django.db import models

from common.models import TimeStampedModel


class Commission(TimeStampedModel):
    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        SETTLED = "SETTLED", "Settled"

    order = models.OneToOneField("orders.Order", on_delete=models.CASCADE, related_name="commission")
    restaurant = models.ForeignKey("restaurants.Restaurant", on_delete=models.CASCADE, related_name="commissions")
    gross_amount = models.DecimalField(max_digits=10, decimal_places=2)
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2)
    commission_amount = models.DecimalField(max_digits=10, decimal_places=2)
    net_restaurant_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RECORDED, db_index=True)

    class Meta:
        db_table = "qb_commissions"
        ordering = ["-created_at"]
