import pytest

from apps.orders.models import Order
from apps.orders.services import OrderStateMachine
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_valid_order_transitions_record_history(customer_with_address):
    cust, addr = customer_with_address
    order = Order.objects.create(
        order_number="QB-SM-1", customer=cust, restaurant=RestaurantFactory(), status=Order.Status.PLACED
    )
    OrderStateMachine.transition(order, Order.Status.ACCEPTED, actor=cust, reason="Accepted")
    OrderStateMachine.transition(order, Order.Status.PREPARING, actor=cust, reason="Cooking")
    assert order.status_history.count() == 2
