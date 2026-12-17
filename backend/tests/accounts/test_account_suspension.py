import pytest

from apps.accounts.models import User


@pytest.mark.django_db
def test_admin_can_suspend_customer(make_user, auth_client):
    sa = make_user("sa.susp@qb.local", "super_admin", is_superuser=True)
    cust = make_user("cust.susp@qb.local", "customer")
    res = auth_client(sa).post(
        f"/api/v1/accounts/users/{cust.id}/status/", {"status": "SUSPENDED", "reason": "Abuse"}, format="json"
    )
    assert res.status_code == 200
    cust.refresh_from_db()
    assert cust.status == User.Status.SUSPENDED
    assert cust.is_active is False
