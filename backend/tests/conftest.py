"""Shared pytest fixtures for QuickBite backend test suite."""

import pytest
from rest_framework.test import APIClient

from apps.accounts.services import AccountService
from apps.authorization.services import RBACService
from apps.customers.models import CustomerAddress


@pytest.fixture(autouse=True)
def fast_password_hasher(settings):
    """Use MD5 hasher and in-memory Celery/Channels during tests."""
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
    settings.CELERY_TASK_ALWAYS_EAGER = True
    settings.CELERY_BROKER_URL = "memory://"
    settings.CELERY_RESULT_BACKEND = "cache+memory://"
    settings.USE_IN_MEMORY_CHANNEL_LAYER = True


@pytest.fixture
def seed_rbac(db):
    from apps.authorization.models import Role

    if not Role.objects.exists():
        RBACService.seed_defaults()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def make_user(seed_rbac):
    def _make(
        email: str,
        role_slug: str = "customer",
        password: str = "QuickBite@123",
        is_superuser: bool = False,
        restaurant_id=None,
    ):
        user = AccountService.create_account(
            email=email,
            full_name=email.split("@")[0].replace(".", " ").title(),
            password=password,
            is_email_verified=True,
        )
        if is_superuser:
            user.is_superuser = True
            user.is_staff = True
            user.save(update_fields=["is_superuser", "is_staff"])
        if role_slug:
            RBACService.assign_role_by_slug(None, user, role_slug, restaurant_id=restaurant_id, reason="Test fixture")
        return user

    return _make


@pytest.fixture
def auth_client(api_client):
    def _auth(user):
        client = APIClient()
        client.force_authenticate(user=user)
        return client

    return _auth


@pytest.fixture
def customer_with_address(make_user):
    user = make_user("cust.fixture@quickbite.local", "customer")
    addr = CustomerAddress.objects.create(
        user=user,
        label="HOME",
        street_address="100 Main St",
        city="Bengaluru",
        state="Karnataka",
        postal_code="560038",
        is_default=True,
    )
    return user, addr
