import pytest

from apps.kitchen_management.services import KitchenService
from apps.orders.models import Order
from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_kitchen_start_prep_updates_order_to_preparing(make_user, auth_client, customer_with_address):
    owner = make_user("ko1@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "K1", "cuisine_type": "Indian", "phone": "+919900001401", "email": "k1@qb.local"}
    )
    chef = make_user("ks1@qb.local", "kitchen_staff", restaurant_id=rest.id)
    cust, _ = customer_with_address
    order = Order.objects.create(order_number="QB-KOT-2", customer=cust, restaurant=rest, status=Order.Status.ACCEPTED)
    ticket = KitchenService.create_ticket_for_order(order)
    res = auth_client(chef).post(f"/api/v1/kitchen/tickets/{ticket.id}/start/", {}, format="json")
    assert res.status_code == 200
    order.refresh_from_db()
    assert order.status == Order.Status.PREPARING
