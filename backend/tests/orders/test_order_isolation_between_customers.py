import pytest

from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_customer_cannot_view_other_customers_order(make_user, auth_client):
    c1 = make_user("oc1@qb.local", "customer")
    c2 = make_user("oc2@qb.local", "customer")
    order = Order.objects.create(
        order_number="QB-ISO-1", customer=c1, restaurant=RestaurantFactory(), status=Order.Status.PLACED
    )
    res = auth_client(c2).get(f"/api/v1/orders/{order.id}/")
    assert res.status_code == 404
