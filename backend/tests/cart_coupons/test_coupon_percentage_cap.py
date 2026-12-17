from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.coupons.models import Coupon
from tests.factories import FoodItemFactory


@pytest.mark.django_db
def test_percentage_coupon_respects_max_cap(make_user, auth_client):
    cust = make_user("cc5@qb.local", "customer")
    item = FoodItemFactory(price=Decimal("500.00"))
    now = timezone.now()
    Coupon.objects.create(
        code="CAP100",
        discount_type="PERCENTAGE",
        discount_value=Decimal("50.00"),
        max_discount_amount=Decimal("100.00"),
        valid_from=now - timedelta(days=1),
        valid_until=now + timedelta(days=5),
    )
    c = auth_client(cust)
    c.post("/api/v1/cart/items/", {"food_item_id": str(item.id), "quantity": 1}, format="json")
    res = c.post("/api/v1/cart/coupon/", {"code": "CAP100"}, format="json")
    assert res.status_code == 200
    assert res.data["data"]["discount_amount"] == "100.00"
