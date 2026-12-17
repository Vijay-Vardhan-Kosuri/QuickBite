import pytest

from apps.accounts.models import User


@pytest.mark.django_db
def test_account_locks_after_failed_attempts(api_client, make_user):
    make_user("lockme@qb.local", "customer", "QuickBite@123")
    for _ in range(5):
        api_client.post(
            "/api/v1/auth/login/", {"email": "lockme@qb.local", "password": "WrongPassword1"}, format="json"
        )
    user = User.objects.get(email="lockme@qb.local")
    assert user.status == User.Status.LOCKED
    assert user.is_locked is True
