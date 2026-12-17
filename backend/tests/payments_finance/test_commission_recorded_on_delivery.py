from decimal import Decimal

import pytest

from apps.commissions.models import Commission
from apps.orders.models import Order
from apps.orders.services import OrderStateMachine
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_commission_calculated_on_order_delivered(customer_with_address):
    cust, _ = customer_with_address
    rest = RestaurantFactory(commission_rate=Decimal("15.00"))
    order = Order.objects.create(
        order_number="QB-COM-1",
        customer=cust,
        restaurant=rest,
        status=Order.Status.OUT_FOR_DELIVERY,
        subtotal=Decimal("1000.00"),
        grand_total=Decimal("1050.00"),
    )
    OrderStateMachine.transition(order, Order.Status.DELIVERED, actor=cust)
    comm = Commission.objects.get(order=order)
    assert comm.commission_amount == Decimal("150.00")
    assert comm.net_restaurant_amount == Decimal("850.00")
