from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.coupons.models import Coupon
from apps.orders.models import Order
from tests.factories import FoodItemFactory, RestaurantFactory


@pytest.mark.django_db
def test_first_order_coupon_rejected_for_repeat_customer(make_user, auth_client):
    cust = make_user("cc9@qb.local", "customer")
    rest = RestaurantFactory()
    Order.objects.create(
        order_number="QB-PRIOR-1",
        customer=cust,
        restaurant=rest,
        status=Order.Status.DELIVERED,
        grand_total=Decimal("200.00"),
    )
    item = FoodItemFactory(restaurant=rest, price=Decimal("300.00"))
    now = timezone.now()
    Coupon.objects.create(
        code="FIRST50",
        discount_type="FIXED",
        discount_value=Decimal("50.00"),
        is_first_order_only=True,
        valid_from=now - timedelta(days=1),
        valid_until=now + timedelta(days=5),
    )
    c = auth_client(cust)
    c.post("/api/v1/cart/items/", {"food_item_id": str(item.id), "quantity": 1}, format="json")
    res = c.post("/api/v1/cart/coupon/", {"code": "FIRST50"}, format="json")
    assert res.status_code == 422
