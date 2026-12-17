import pytest

from apps.kitchen_management.services import KitchenService
from apps.orders.models import Order
from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_kitchen_manager_updates_ticket_priority(make_user, auth_client, customer_with_address):
    owner = make_user("ko3@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "K3", "cuisine_type": "Indian", "phone": "+919900001403", "email": "k3@qb.local"}
    )
    km = make_user("km3@qb.local", "kitchen_manager", restaurant_id=rest.id)
    cust, _ = customer_with_address
    order = Order.objects.create(order_number="QB-KOT-4", customer=cust, restaurant=rest, status=Order.Status.ACCEPTED)
    ticket = KitchenService.create_ticket_for_order(order)
    res = auth_client(km).post(f"/api/v1/kitchen/tickets/{ticket.id}/priority/", {"priority": "URGENT"}, format="json")
    assert res.status_code == 200
    assert res.data["data"]["priority"] == "URGENT"
