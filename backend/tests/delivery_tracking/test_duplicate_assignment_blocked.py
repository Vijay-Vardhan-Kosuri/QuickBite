import pytest

from apps.delivery_partners.models import DeliveryPartnerProfile
from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_duplicate_active_delivery_assignment_blocked(make_user, auth_client, customer_with_address):
    cust, _ = customer_with_address
    dm = make_user("dm.dup@qb.local", "delivery_manager")
    dp1 = DeliveryPartnerProfile.objects.create(
        user=make_user("dp.d1@qb.local", "delivery_partner"), verification_status="VERIFIED"
    )
    dp2 = DeliveryPartnerProfile.objects.create(
        user=make_user("dp.d2@qb.local", "delivery_partner"), verification_status="VERIFIED"
    )
    order = Order.objects.create(
        order_number="QB-DP-2", customer=cust, restaurant=RestaurantFactory(), status=Order.Status.READY_FOR_PICKUP
    )
    c = auth_client(dm)
    assert (
        c.post(
            "/api/v1/deliveries/assignments/assign/",
            {"order_id": str(order.id), "partner_id": str(dp1.id)},
            format="json",
        ).status_code
        == 201
    )
    assert (
        c.post(
            "/api/v1/deliveries/assignments/assign/",
            {"order_id": str(order.id), "partner_id": str(dp2.id)},
            format="json",
        ).status_code
        == 422
    )
