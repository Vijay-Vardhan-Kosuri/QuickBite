import pytest

from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_customer_cannot_cancel_preparing_order(customer_with_address, auth_client):
    cust, _ = customer_with_address
    order = Order.objects.create(
        order_number="QB-CAN-2", customer=cust, restaurant=RestaurantFactory(), status=Order.Status.PREPARING
    )
    res = auth_client(cust).post(f"/api/v1/orders/{order.id}/cancel/", {"reason": "Too late"}, format="json")
    assert res.status_code == 422
