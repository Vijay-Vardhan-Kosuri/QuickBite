from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.coupons.models import Coupon
from tests.factories import FoodItemFactory


@pytest.mark.django_db
def test_coupon_exceeding_global_limit_rejected(make_user, auth_client):
    cust = make_user("cc8@qb.local", "customer")
    item = FoodItemFactory(price=Decimal("300.00"))
    now = timezone.now()
    Coupon.objects.create(
        code="MAXED",
        discount_type="FIXED",
        discount_value=Decimal("50.00"),
        usage_limit=1,
        used_count=1,
        valid_from=now - timedelta(days=1),
        valid_until=now + timedelta(days=5),
    )
    c = auth_client(cust)
    c.post("/api/v1/cart/items/", {"food_item_id": str(item.id), "quantity": 1}, format="json")
    res = c.post("/api/v1/cart/coupon/", {"code": "MAXED"}, format="json")
    assert res.status_code == 422
