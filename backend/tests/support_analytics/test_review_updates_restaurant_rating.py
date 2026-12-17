from decimal import Decimal

import pytest

from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_review_recalculates_restaurant_average_rating(customer_with_address, auth_client):
    cust, _ = customer_with_address
    rest = RestaurantFactory(average_rating=Decimal("0.00"), total_reviews=0)
    order = Order.objects.create(order_number="QB-REV-1", customer=cust, restaurant=rest, status=Order.Status.DELIVERED)
    res = auth_client(cust).post(
        "/api/v1/reviews/", {"order": str(order.id), "rating": 5, "comment": "Great!"}, format="json"
    )
    assert res.status_code == 201
    rest.refresh_from_db()
    assert rest.average_rating == Decimal("5.00")
    assert rest.total_reviews == 1
