import pytest

from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_customer_can_cancel_placed_order(customer_with_address, auth_client):
    cust, _ = customer_with_address
    order = Order.objects.create(
        order_number="QB-CAN-1", customer=cust, restaurant=RestaurantFactory(), status=Order.Status.PLACED
    )
    res = auth_client(cust).post(f"/api/v1/orders/{order.id}/cancel/", {"reason": "Ordered by mistake"}, format="json")
    assert res.status_code == 200
    assert res.data["data"]["status"] == "CANCELLED"
