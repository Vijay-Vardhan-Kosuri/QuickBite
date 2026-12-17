from django.db import models

from common.models import TimeStampedModel


class DeliveryTrackingRecord(TimeStampedModel):
    order = models.ForeignKey("orders.Order", on_delete=models.CASCADE, related_name="tracking_records")
    partner = models.ForeignKey(
        "delivery_partners.DeliveryPartnerProfile",
        on_delete=models.CASCADE,
        related_name="tracking_records",
    )
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    speed_kmh = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    eta_minutes = models.PositiveIntegerField(default=15)
    is_simulated_dev_mode = models.BooleanField(default=False)

    class Meta:
        db_table = "qb_delivery_tracking_records"
        ordering = ["-created_at"]
