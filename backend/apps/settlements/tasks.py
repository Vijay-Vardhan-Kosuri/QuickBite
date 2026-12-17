from celery import shared_task

from apps.restaurants.models import Restaurant
from common.exceptions import BusinessRuleViolation

from .services import SettlementService


@shared_task(name="settlements.tasks.generate_daily_settlements")
def generate_daily_settlements():
    created = 0
    for restaurant in Restaurant.objects.filter(is_active=True):
        try:
            SettlementService.generate_for_restaurant(restaurant)
            created += 1
        except BusinessRuleViolation:
            continue
    return {"settlements_created": created}
