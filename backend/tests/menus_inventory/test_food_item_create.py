import pytest

from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_create_food_item(make_user, auth_client):
    owner = make_user("m3@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "Item Rest", "cuisine_type": "Asian", "phone": "+919900001203", "email": "m3@qb.local"}
    )
    res = auth_client(owner).post(
        "/api/v1/food-items/",
        {"restaurant": str(rest.id), "name": "Miso Ramen", "price": "350.00", "dietary_type": "VEG"},
        format="json",
    )
    assert res.status_code == 201
    assert res.data["data"]["effective_price"] == "350.00"
