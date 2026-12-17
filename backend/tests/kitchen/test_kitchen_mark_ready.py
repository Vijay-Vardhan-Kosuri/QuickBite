import pytest

from apps.kitchen_management.services import KitchenService
from apps.orders.models import Order
from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_kitchen_mark_ready_transitions_order(make_user, auth_client, customer_with_address):
    owner = make_user("ko2@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "K2", "cuisine_type": "Indian", "phone": "+919900001402", "email": "k2@qb.local"}
    )
    chef = make_user("ks2@qb.local", "kitchen_staff", restaurant_id=rest.id)
    cust, _ = customer_with_address
    order = Order.objects.create(order_number="QB-KOT-3", customer=cust, restaurant=rest, status=Order.Status.ACCEPTED)
    ticket = KitchenService.create_ticket_for_order(order)
    res = auth_client(chef).post(f"/api/v1/kitchen/tickets/{ticket.id}/ready/", {}, format="json")
    assert res.status_code == 200
    order.refresh_from_db()
    assert order.status == Order.Status.READY_FOR_PICKUP
