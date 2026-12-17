import pytest

from apps.orders.models import Order
from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_restaurant_owner_can_reject_order(make_user, customer_with_address, auth_client):
    owner = make_user("ro.rej@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "Rej Rest", "cuisine_type": "Indian", "phone": "+919900001301", "email": "rej@qb.local"}
    )
    cust, _ = customer_with_address
    order = Order.objects.create(order_number="QB-REJ-1", customer=cust, restaurant=rest, status=Order.Status.PLACED)
    res = auth_client(owner).post(f"/api/v1/orders/{order.id}/reject/", {"reason": "Kitchen closed"}, format="json")
    assert res.status_code == 200
    assert res.data["data"]["status"] == "REJECTED"
