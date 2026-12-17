import pytest

from apps.delivery_partners.models import DeliveryPartnerProfile
from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_unassigned_partner_cannot_publish_location(make_user, auth_client, customer_with_address):
    cust, _ = customer_with_address
    dp_user = make_user("dp.un@qb.local", "delivery_partner")
    DeliveryPartnerProfile.objects.create(user=dp_user, verification_status="VERIFIED")
    order = Order.objects.create(
        order_number="QB-TRK-2", customer=cust, restaurant=RestaurantFactory(), status=Order.Status.OUT_FOR_DELIVERY
    )
    res = auth_client(dp_user).post(
        "/api/v1/tracking/update-location/",
        {"order_id": str(order.id), "latitude": "12.9", "longitude": "77.5"},
        format="json",
    )
    assert res.status_code == 403
