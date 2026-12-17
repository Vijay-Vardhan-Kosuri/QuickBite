import pytest

from apps.delivery.services import DeliveryService
from apps.delivery_partners.models import DeliveryPartnerProfile
from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_partner_rejection_returns_order_to_ready_for_pickup(make_user, customer_with_address):
    cust, _ = customer_with_address
    dm = make_user("dm.rj@qb.local", "delivery_manager")
    dp_user = make_user("dp.rj@qb.local", "delivery_partner")
    dp = DeliveryPartnerProfile.objects.create(user=dp_user, verification_status="VERIFIED")
    order = Order.objects.create(
        order_number="QB-DP-3", customer=cust, restaurant=RestaurantFactory(), status=Order.Status.READY_FOR_PICKUP
    )
    asg = DeliveryService.assign_partner(order, dp, dm)
    DeliveryService.respond(asg, dp_user, accept=False, reason="Flat tire")
    order.refresh_from_db()
    assert order.status == Order.Status.READY_FOR_PICKUP
