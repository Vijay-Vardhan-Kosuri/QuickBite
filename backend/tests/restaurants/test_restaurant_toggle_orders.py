import pytest

from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_owner_toggles_accepting_orders(make_user, auth_client):
    owner = make_user("ro3@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "Toggle Rest", "cuisine_type": "Thai", "phone": "+919900001103", "email": "t@qb.local"}
    )
    res = auth_client(owner).post(f"/api/v1/restaurants/{rest.id}/toggle-orders/", {}, format="json")
    assert res.status_code == 200
    assert res.data["data"]["is_accepting_orders"] is False
