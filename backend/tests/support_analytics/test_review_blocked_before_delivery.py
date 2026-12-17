import pytest

from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_cannot_review_undelivered_order(customer_with_address, auth_client):
    cust, _ = customer_with_address
    order = Order.objects.create(
        order_number="QB-REV-2", customer=cust, restaurant=RestaurantFactory(), status=Order.Status.PREPARING
    )
    res = auth_client(cust).post("/api/v1/reviews/", {"order": str(order.id), "rating": 4}, format="json")
    assert res.status_code == 422
