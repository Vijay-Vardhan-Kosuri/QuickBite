import pytest

from apps.authorization.models import Permission


@pytest.mark.django_db
def test_core_permissions_exist(seed_rbac):
    for code in ["restaurant.create", "order.update", "payment.refund", "rbac.manage", "audit.read"]:
        assert Permission.objects.filter(codename=code).exists()
