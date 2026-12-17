import pytest

from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_create_menu(make_user, auth_client):
    owner = make_user("m1@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "Menu Rest", "cuisine_type": "Asian", "phone": "+919900001201", "email": "m1@qb.local"}
    )
    res = auth_client(owner).post(
        "/api/v1/menus/", {"restaurant": str(rest.id), "name": "Lunch Special"}, format="json"
    )
    assert res.status_code == 201
