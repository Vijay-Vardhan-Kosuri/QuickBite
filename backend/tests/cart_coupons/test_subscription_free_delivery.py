from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.subscriptions.models import CustomerSubscription, SubscriptionPlan
from tests.factories import FoodItemFactory, RestaurantFactory


@pytest.mark.django_db
def test_plus_subscription_waives_delivery_fee(make_user, auth_client):
    cust = make_user("cc10@qb.local", "customer")
    plan = SubscriptionPlan.objects.create(
        name="Plus", slug="plus-test", price_monthly=Decimal("99.00"), free_delivery_min_order=Decimal("199.00")
    )
    CustomerSubscription.objects.create(
        user=cust,
        plan=plan,
        status="ACTIVE",
        starts_at=timezone.now() - timedelta(days=1),
        expires_at=timezone.now() + timedelta(days=29),
    )
    rest = RestaurantFactory(delivery_fee=Decimal("40.00"))
    item = FoodItemFactory(restaurant=rest, price=Decimal("250.00"))
    res = auth_client(cust).post("/api/v1/cart/items/", {"food_item_id": str(item.id), "quantity": 1}, format="json")
    assert res.status_code == 201
    assert res.data["data"]["delivery_fee"] == "0.00"
