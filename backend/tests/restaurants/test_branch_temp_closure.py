import pytest

from apps.restaurant_branches.models import RestaurantBranch
from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_branch_temporary_closure(make_user, auth_client):
    owner = make_user("ro6@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "Close Branch", "cuisine_type": "Italian", "phone": "+919900001106", "email": "cb@qb.local"}
    )
    br = RestaurantBranch.objects.create(
        restaurant=rest,
        name="Main",
        code="M1",
        phone="+919900001106",
        street_address="1 St",
        city="BLR",
        state="KA",
        postal_code="560001",
    )
    res = auth_client(owner).post(
        f"/api/v1/branches/{br.id}/toggle-closure/", {"reason": "Power outage"}, format="json"
    )
    assert res.status_code == 200
    assert res.data["data"]["is_temporarily_closed"] is True
    assert res.data["data"]["is_open"] is False
