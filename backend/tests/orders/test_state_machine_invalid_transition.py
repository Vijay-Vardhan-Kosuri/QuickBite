import pytest

from apps.orders.models import Order
from apps.orders.services import OrderStateMachine
from common.exceptions import StateTransitionError
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_invalid_transition_placed_to_delivered_blocked(customer_with_address):
    cust, _ = customer_with_address
    order = Order.objects.create(
        order_number="QB-SM-2", customer=cust, restaurant=RestaurantFactory(), status=Order.Status.PLACED
    )
    with pytest.raises(StateTransitionError):
        OrderStateMachine.transition(order, Order.Status.DELIVERED, actor=cust)
