import pytest


@pytest.mark.django_db
def test_user_cannot_suspend_self(make_user, auth_client):
    sa = make_user("sa.self@qb.local", "super_admin", is_superuser=True)
    res = auth_client(sa).post(f"/api/v1/accounts/users/{sa.id}/status/", {"status": "SUSPENDED"}, format="json")
    assert res.status_code == 422
