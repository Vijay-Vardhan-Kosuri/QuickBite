import pytest

from apps.kitchen_management.services import KitchenService
from apps.orders.models import Order
from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_other_restaurant_kitchen_cannot_view_ticket(make_user, auth_client, customer_with_address):
    o1 = make_user("ko5a@qb.local", "restaurant_owner")
    o2 = make_user("ko5b@qb.local", "restaurant_owner")
    r1 = RestaurantService.create_restaurant(
        o1, {"name": "K5A", "cuisine_type": "Indian", "phone": "+919900001405", "email": "k5a@qb.local"}
    )
    RestaurantService.create_restaurant(
        o2, {"name": "K5B", "cuisine_type": "Indian", "phone": "+919900001406", "email": "k5b@qb.local"}
    )
    cust, _ = customer_with_address
    order = Order.objects.create(order_number="QB-KOT-6", customer=cust, restaurant=r1, status=Order.Status.ACCEPTED)
    ticket = KitchenService.create_ticket_for_order(order)
    res = auth_client(o2).get(f"/api/v1/kitchen/tickets/{ticket.id}/")
    assert res.status_code == 404
