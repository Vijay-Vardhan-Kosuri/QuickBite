import pytest

from apps.food_items.models import FoodItem
from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_create_customization_group_and_option(make_user, auth_client):
    owner = make_user("m7@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "Cust Rest", "cuisine_type": "Pizza", "phone": "+919900001207", "email": "m7@qb.local"}
    )
    item = FoodItem.objects.create(restaurant=rest, name="Pizza", slug="pizza", price="300.00")
    c = auth_client(owner)
    g_res = c.post(
        "/api/v1/food-customizations/groups/",
        {"food_item": str(item.id), "name": "Crust", "selection_type": "SINGLE", "is_required": True},
        format="json",
    )
    assert g_res.status_code == 201
    o_res = c.post(
        "/api/v1/food-customizations/options/",
        {"group": g_res.data["id"], "name": "Cheese Burst", "additional_price": "80.00"},
        format="json",
    )
    assert o_res.status_code == 201
