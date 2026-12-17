"""Acceptance Scenario 1: Complete Customer Ordering Lifecycle."""

from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.coupons.models import Coupon
from apps.food_customization.models import CustomizationGroup, CustomizationOption
from apps.food_items.models import FoodItem
from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
@pytest.mark.integration
def test_scenario_1_customer_ordering_end_to_end(api_client, seed_rbac):
    # 1. Customer registers and logs in
    reg_res = api_client.post(
        "/api/v1/auth/register/",
        {
            "email": "sc1.cust@quickbite.local",
            "full_name": "Scenario One",
            "password": "StrongPassword!123",
            "role_slug": "customer",
        },
        format="json",
    )
    assert reg_res.status_code == 201
    token = reg_res.data["data"]["tokens"]["access"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    # 2-4. Browse restaurants and view menu
    rest = RestaurantFactory(name="Tandoor Palace", delivery_fee=Decimal("30.00"))
    item = FoodItem.objects.create(restaurant=rest, name="Butter Naan", slug="butter-naan", price=Decimal("200.00"))
    grp = CustomizationGroup.objects.create(food_item=item, name="Extra", selection_type="SINGLE")
    opt = CustomizationOption.objects.create(group=grp, name="Garlic Butter", additional_price=Decimal("40.00"))

    list_res = api_client.get("/api/v1/restaurants/")
    assert list_res.status_code == 200
    assert list_res.data["count"] >= 1

    # 5-6. Select food item & customization, add to cart
    cart_res = api_client.post(
        "/api/v1/cart/items/",
        {"food_item_id": str(item.id), "quantity": 2, "selected_option_ids": [str(opt.id)]},
        format="json",
    )
    assert cart_res.status_code == 201
    assert cart_res.data["data"]["subtotal"] == "480.00"

    # 7. Apply eligible coupon
    now = timezone.now()
    Coupon.objects.create(
        code="SC1SAVE50",
        discount_type="FIXED",
        discount_value=Decimal("50.00"),
        min_order_value=Decimal("200.00"),
        valid_from=now - timedelta(days=1),
        valid_until=now + timedelta(days=10),
    )
    cpn_res = api_client.post("/api/v1/cart/coupon/", {"code": "SC1SAVE50"}, format="json")
    assert cpn_res.status_code == 200
    assert cpn_res.data["data"]["discount_amount"] == "50.00"

    # 8-9. Select delivery address and checkout
    addr_res = api_client.post(
        "/api/v1/customers/addresses/",
        {"label": "HOME", "street_address": "12 Park St", "city": "Bengaluru", "state": "KA", "postal_code": "560001"},
        format="json",
    )
    assert addr_res.status_code == 201
    addr_id = addr_res.data["data"]["id"]

    chk_res = api_client.post(
        "/api/v1/orders/checkout/",
        {"address_id": addr_id, "payment_method": "UPI"},
        format="json",
    )
    assert chk_res.status_code == 201
    order_id = chk_res.data["data"]["id"]

    # 10-12. Payment verification -> Order PLACED + confirmation notification
    pay_init = api_client.post(
        "/api/v1/payments/initiate/",
        {"order_id": order_id, "payment_method": "UPI", "idempotency_key": f"sc1-{order_id}"},
        format="json",
    )
    assert pay_init.status_code == 201
    pay_ver = api_client.post(f"/api/v1/payments/{pay_init.data['data']['id']}/verify/", {}, format="json")
    assert pay_ver.status_code == 200
    assert pay_ver.data["data"]["status"] == "SUCCESS"

    order = Order.objects.get(id=order_id)
    assert order.status == Order.Status.PLACED
