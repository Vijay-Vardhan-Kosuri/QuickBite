import pytest

from apps.authentication.services import AuthService


@pytest.mark.django_db
def test_password_reset_flow(make_user, api_client):
    user = make_user("reset@qb.local", "customer", "OldPass!1234")
    code = AuthService.request_password_reset(user.email)
    assert code is not None
    res = api_client.post(
        "/api/v1/auth/password-reset/confirm/", {"code": code, "new_password": "NewStrongPass!99"}, format="json"
    )
    assert res.status_code == 200
    user.refresh_from_db()
    assert user.check_password("NewStrongPass!99")
