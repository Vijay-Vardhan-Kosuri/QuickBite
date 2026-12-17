from django.db import models

from common.models import TimeStampedModel


class Promotion(TimeStampedModel):
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True, default="")
    banner_url = models.URLField(blank=True, default="")
    restaurant = models.ForeignKey(
        "restaurants.Restaurant", on_delete=models.CASCADE, null=True, blank=True, related_name="promotions"
    )
    discount_text = models.CharField(max_length=80, blank=True, default="")
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    is_active = models.BooleanField(default=True, db_index=True)
    impressions_count = models.PositiveIntegerField(default=0)
    clicks_count = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "qb_promotions"
        ordering = ["-created_at"]
