import pytest

from apps.food_items.models import FoodItem
from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_toggle_food_item_availability(make_user, auth_client):
    owner = make_user("m6@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "Avail Rest", "cuisine_type": "Asian", "phone": "+919900001206", "email": "m6@qb.local"}
    )
    item = FoodItem.objects.create(restaurant=rest, name="Sushi", slug="sushi", price="400.00")
    res = auth_client(owner).post(f"/api/v1/food-items/{item.id}/toggle-availability/", {}, format="json")
    assert res.status_code == 200
    assert res.data["data"]["is_available"] is False
