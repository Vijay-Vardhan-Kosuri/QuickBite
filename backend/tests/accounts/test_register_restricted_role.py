import pytest


@pytest.mark.django_db
def test_cannot_self_register_super_admin(api_client, seed_rbac):
    res = api_client.post(
        "/api/v1/auth/register/",
        {"email": "hack@qb.local", "full_name": "Hacker", "password": "StrongPassword!123", "role_slug": "super_admin"},
        format="json",
    )
    assert res.status_code == 400
