import pytest

from apps.notifications.models import NotificationPreference
from apps.notifications.services import NotificationService


@pytest.mark.django_db
def test_promo_notification_skipped_when_opted_out(make_user):
    cust = make_user("not2@qb.local", "customer")
    NotificationPreference.objects.create(user=cust, promo_enabled=False)
    n = NotificationService.create_notification(cust, "Sale", "50% off", category="PROMO")
    assert n is None
