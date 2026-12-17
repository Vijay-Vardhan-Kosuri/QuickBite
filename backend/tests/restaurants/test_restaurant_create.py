import pytest


@pytest.mark.django_db
def test_owner_creates_restaurant(make_user, auth_client):
    owner = make_user("ro1@qb.local", "restaurant_owner")
    res = auth_client(owner).post(
        "/api/v1/restaurants/",
        {"name": "Curry House", "cuisine_type": "Indian", "phone": "+919900001100", "email": "ch@qb.local"},
        format="json",
    )
    assert res.status_code == 201
    assert res.data["data"]["verification_status"] == "PENDING"
