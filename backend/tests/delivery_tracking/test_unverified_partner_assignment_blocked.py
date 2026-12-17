import pytest

from apps.delivery_partners.models import DeliveryPartnerProfile
from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_cannot_assign_unverified_delivery_partner(make_user, auth_client, customer_with_address):
    cust, _ = customer_with_address
    dm = make_user("dm.unv@qb.local", "delivery_manager")
    dp_user = make_user("dp.unv@qb.local", "delivery_partner")
    dp = DeliveryPartnerProfile.objects.create(user=dp_user, verification_status="PENDING")
    order = Order.objects.create(
        order_number="QB-DP-1", customer=cust, restaurant=RestaurantFactory(), status=Order.Status.READY_FOR_PICKUP
    )
    res = auth_client(dm).post(
        "/api/v1/deliveries/assignments/assign/", {"order_id": str(order.id), "partner_id": str(dp.id)}, format="json"
    )
    assert res.status_code == 422
