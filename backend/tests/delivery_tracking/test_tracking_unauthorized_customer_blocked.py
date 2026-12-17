import pytest

from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_other_customer_cannot_track_order(make_user, auth_client):
    c1 = make_user("t1@qb.local", "customer")
    c2 = make_user("t2@qb.local", "customer")
    order = Order.objects.create(
        order_number="QB-TRK-1", customer=c1, restaurant=RestaurantFactory(), status=Order.Status.OUT_FOR_DELIVERY
    )
    res = auth_client(c2).get(f"/api/v1/tracking/order/{order.id}/")
    assert res.status_code == 403
