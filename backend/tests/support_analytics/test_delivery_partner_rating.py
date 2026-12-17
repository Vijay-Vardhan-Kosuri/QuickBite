import pytest

from apps.delivery.models import DeliveryAssignment
from apps.delivery_partners.models import DeliveryPartnerProfile
from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_customer_rates_delivery_partner(make_user, customer_with_address, auth_client):
    cust, _ = customer_with_address
    dp = DeliveryPartnerProfile.objects.create(
        user=make_user("dp.rat@qb.local", "delivery_partner"), verification_status="VERIFIED"
    )
    order = Order.objects.create(
        order_number="QB-RAT-1", customer=cust, restaurant=RestaurantFactory(), status=Order.Status.DELIVERED
    )
    DeliveryAssignment.objects.create(order=order, partner=dp, status="DELIVERED")
    res = auth_client(cust).post(
        "/api/v1/ratings/delivery-partners/", {"order": str(order.id), "score": 5, "feedback": "Polite"}, format="json"
    )
    assert res.status_code == 201
