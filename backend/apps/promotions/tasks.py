from celery import shared_task
from django.utils import timezone

from .models import Promotion


@shared_task(name="promotions.tasks.deactivate_expired_promotions")
def deactivate_expired_promotions():
    updated = Promotion.objects.filter(is_active=True, end_date__lt=timezone.now()).update(is_active=False)
    return {"deactivated": updated}
