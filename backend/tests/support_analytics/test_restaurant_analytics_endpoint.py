import pytest

from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_restaurant_analytics_accessible_to_owner(make_user, auth_client):
    owner = make_user("ro.an@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "An Rest", "cuisine_type": "Indian", "phone": "+919900001501", "email": "an@qb.local"}
    )
    res = auth_client(owner).get(f"/api/v1/analytics/restaurant/?restaurant_id={rest.id}")
    assert res.status_code == 200
    assert "revenue" in res.data["data"]
