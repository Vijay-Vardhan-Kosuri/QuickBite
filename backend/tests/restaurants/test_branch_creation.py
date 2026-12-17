import pytest

from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_owner_creates_branch(make_user, auth_client):
    owner = make_user("ro5@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "Multi Branch", "cuisine_type": "Italian", "phone": "+919900001105", "email": "mb@qb.local"}
    )
    res = auth_client(owner).post(
        "/api/v1/branches/",
        {
            "restaurant": str(rest.id),
            "name": "Koramangala",
            "code": "KRM-1",
            "phone": "+919900001105",
            "street_address": "80ft Rd",
            "city": "Bengaluru",
            "state": "KA",
            "postal_code": "560034",
        },
        format="json",
    )
    assert res.status_code == 201
