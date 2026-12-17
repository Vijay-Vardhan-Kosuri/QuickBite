import pytest

from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_create_food_category(make_user, auth_client):
    owner = make_user("m2@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "Cat Rest", "cuisine_type": "Asian", "phone": "+919900001202", "email": "m2@qb.local"}
    )
    res = auth_client(owner).post(
        "/api/v1/food-categories/", {"restaurant": str(rest.id), "name": "Desserts"}, format="json"
    )
    assert res.status_code == 201
