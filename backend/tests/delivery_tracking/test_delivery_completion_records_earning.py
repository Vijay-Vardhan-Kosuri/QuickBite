import pytest

from apps.delivery.services import DeliveryService
from apps.delivery_partners.models import DeliveryEarning, DeliveryPartnerProfile
from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_completing_delivery_credits_partner_earnings(make_user, customer_with_address):
    cust, _ = customer_with_address
    dm = make_user("dm.er@qb.local", "delivery_manager")
    dp_user = make_user("dp.er@qb.local", "delivery_partner")
    dp = DeliveryPartnerProfile.objects.create(user=dp_user, verification_status="VERIFIED")
    order = Order.objects.create(
        order_number="QB-DP-4", customer=cust, restaurant=RestaurantFactory(), status=Order.Status.READY_FOR_PICKUP
    )
    asg = DeliveryService.assign_partner(order, dp, dm)
    DeliveryService.respond(asg, dp_user, accept=True)
    DeliveryService.confirm_pickup(asg, dp_user)
    DeliveryService.complete_delivery(asg, dp_user)
    assert DeliveryEarning.objects.filter(partner=dp, order=order).exists()
