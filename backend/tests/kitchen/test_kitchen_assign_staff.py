import pytest

from apps.kitchen_management.services import KitchenService
from apps.orders.models import Order
from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_kitchen_manager_assigns_ticket_to_staff(make_user, auth_client, customer_with_address):
    owner = make_user("ko4@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "K4", "cuisine_type": "Indian", "phone": "+919900001404", "email": "k4@qb.local"}
    )
    km = make_user("km4@qb.local", "kitchen_manager", restaurant_id=rest.id)
    ks = make_user("ks4@qb.local", "kitchen_staff", restaurant_id=rest.id)
    cust, _ = customer_with_address
    order = Order.objects.create(order_number="QB-KOT-5", customer=cust, restaurant=rest, status=Order.Status.ACCEPTED)
    ticket = KitchenService.create_ticket_for_order(order)
    res = auth_client(km).post(f"/api/v1/kitchen/tickets/{ticket.id}/assign/", {"staff_id": str(ks.id)}, format="json")
    assert res.status_code == 200
    assert str(res.data["data"]["assigned_to"]) == str(ks.id)
