from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from common.models import TimeStampedModel


class DeliveryPartnerRating(TimeStampedModel):
    order = models.OneToOneField("orders.Order", on_delete=models.CASCADE, related_name="partner_rating")
    partner = models.ForeignKey(
        "delivery_partners.DeliveryPartnerProfile", on_delete=models.CASCADE, related_name="ratings"
    )
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    score = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    feedback = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        db_table = "qb_delivery_partner_ratings"
