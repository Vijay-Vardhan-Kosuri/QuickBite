import pytest


@pytest.mark.django_db
def test_authenticated_user_updates_own_profile(make_user, auth_client):
    user = make_user("prof@qb.local", "customer")
    client = auth_client(user)
    res = client.patch(
        "/api/v1/accounts/users/me/profile/", {"full_name": "Updated Name", "profile": {"bio": "Foodie"}}, format="json"
    )
    assert res.status_code == 200
    assert res.data["data"]["full_name"] == "Updated Name"
