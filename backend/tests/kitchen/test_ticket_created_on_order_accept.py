import pytest

from apps.kitchen_management.models import KitchenTicket
from apps.orders.models import Order
from apps.orders.services import OrderStateMachine
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_accepting_order_creates_kitchen_ticket(customer_with_address):
    cust, _ = customer_with_address
    order = Order.objects.create(
        order_number="QB-KOT-1", customer=cust, restaurant=RestaurantFactory(), status=Order.Status.PLACED
    )
    OrderStateMachine.transition(order, Order.Status.ACCEPTED, actor=cust)
    assert KitchenTicket.objects.filter(order=order).exists()
