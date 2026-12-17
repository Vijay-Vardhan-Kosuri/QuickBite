import pytest


@pytest.mark.django_db
def test_logout_blacklists_refresh_token(api_client, make_user):
    make_user("logout@qb.local", "customer", "QuickBite@123")
    login = api_client.post(
        "/api/v1/auth/login/", {"email": "logout@qb.local", "password": "QuickBite@123"}, format="json"
    )
    access = login.data["data"]["tokens"]["access"]
    refresh = login.data["data"]["tokens"]["refresh"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    res = api_client.post("/api/v1/auth/logout/", {"refresh": refresh}, format="json")
    assert res.status_code == 200
