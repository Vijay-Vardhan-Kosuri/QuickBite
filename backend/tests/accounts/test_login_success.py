import pytest


@pytest.mark.django_db
def test_login_returns_jwt_tokens(api_client, make_user):
    make_user("login.ok@qb.local", "customer", "QuickBite@123")
    res = api_client.post(
        "/api/v1/auth/login/", {"email": "login.ok@qb.local", "password": "QuickBite@123"}, format="json"
    )
    assert res.status_code == 200
    assert "access" in res.data["data"]["tokens"]
    assert "refresh" in res.data["data"]["tokens"]
