import pytest

from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_toggle_favorite_restaurant(make_user, auth_client):
    cust = make_user("favr@qb.local", "customer")
    rest = RestaurantFactory()
    c = auth_client(cust)
    res1 = c.post("/api/v1/customers/favorites/restaurants/toggle/", {"restaurant_id": str(rest.id)}, format="json")
    assert res1.data["data"]["favorited"] is True
    res2 = c.post("/api/v1/customers/favorites/restaurants/toggle/", {"restaurant_id": str(rest.id)}, format="json")
    assert res2.data["data"]["favorited"] is False
