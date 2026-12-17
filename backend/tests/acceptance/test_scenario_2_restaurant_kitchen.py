"""Acceptance Scenario 2: Restaurant Order Processing & Kitchen Workflow."""

from decimal import Decimal

import pytest

from apps.food_items.models import FoodItem
from apps.kitchen_management.models import KitchenTicket
from apps.orders.models import Order
from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
@pytest.mark.integration
def test_scenario_2_restaurant_and_kitchen_processing(make_user, auth_client, customer_with_address):
    owner = make_user("sc2.owner@quickbite.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner,
        {"name": "Kitchen Flow Bistro", "cuisine_type": "Indian", "phone": "+919900001111", "email": "kf@qb.local"},
    )
    mgr = make_user("sc2.mgr@quickbite.local", "restaurant_manager", restaurant_id=rest.id)
    chef = make_user("sc2.chef@quickbite.local", "kitchen_staff", restaurant_id=rest.id)

    cust, addr = customer_with_address
    item = FoodItem.objects.create(restaurant=rest, name="Masala Dosa", slug="masala-dosa", price=Decimal("150.00"))
    cust_client = auth_client(cust)
    cust_client.post("/api/v1/cart/items/", {"food_item_id": str(item.id), "quantity": 1}, format="json")
    order_res = cust_client.post(
        "/api/v1/orders/checkout/", {"address_id": str(addr.id), "payment_method": "COD"}, format="json"
    )
    assert order_res.status_code == 201
    order_id = order_res.data["data"]["id"]

    # Restaurant manager accepts order -> creates KitchenTicket
    mgr_client = auth_client(mgr)
    acc_res = mgr_client.post(f"/api/v1/orders/{order_id}/accept/", {}, format="json")
    assert acc_res.status_code == 200
    assert acc_res.data["data"]["status"] == "ACCEPTED"

    ticket = KitchenTicket.objects.get(order_id=order_id)
    assert ticket.status == KitchenTicket.Status.NEW

    # Kitchen staff starts prep, completes task, marks ready
    chef_client = auth_client(chef)
    start_res = chef_client.post(f"/api/v1/kitchen/tickets/{ticket.id}/start/", {}, format="json")
    assert start_res.status_code == 200
    assert start_res.data["data"]["status"] == "PREPARING"

    task_id = start_res.data["data"]["tasks"][0]["id"]
    task_res = chef_client.post(f"/api/v1/kitchen/tickets/tasks/{task_id}/complete/", {}, format="json")
    assert task_res.status_code == 200
    assert task_res.data["data"]["status"] == "DONE"

    ready_res = chef_client.post(f"/api/v1/kitchen/tickets/{ticket.id}/ready/", {}, format="json")
    assert ready_res.status_code == 200
    assert Order.objects.get(id=order_id).status == Order.Status.READY_FOR_PICKUP
