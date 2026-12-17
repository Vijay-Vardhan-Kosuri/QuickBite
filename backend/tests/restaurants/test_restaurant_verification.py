import pytest

from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_platform_admin_verifies_restaurant(make_user, auth_client):
    pa = make_user("pa.ver@qb.local", "platform_admin")
    rest = RestaurantFactory(verification_status="PENDING")
    res = auth_client(pa).post(f"/api/v1/restaurants/{rest.id}/verify/", {"status": "VERIFIED"}, format="json")
    assert res.status_code == 200
    assert res.data["data"]["verification_status"] == "VERIFIED"
