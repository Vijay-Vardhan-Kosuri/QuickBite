import pytest

from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_other_owner_cannot_toggle_orders(make_user, auth_client):
    o1 = make_user("ro4a@qb.local", "restaurant_owner")
    o2 = make_user("ro4b@qb.local", "restaurant_owner")
    r1 = RestaurantService.create_restaurant(
        o1, {"name": "R1", "cuisine_type": "Thai", "phone": "+919900001104", "email": "r1@qb.local"}
    )
    res = auth_client(o2).post(f"/api/v1/restaurants/{r1.id}/toggle-orders/", {}, format="json")
    assert res.status_code in (403, 404)
