from django.db import models

from common.models import TimeStampedModel


class PlatformSetting(TimeStampedModel):
    key = models.CharField(max_length=100, unique=True, db_index=True)
    value = models.TextField()
    description = models.TextField(blank=True, default="")
    is_public = models.BooleanField(default=False)

    class Meta:
        db_table = "qb_platform_settings"
        ordering = ["key"]
