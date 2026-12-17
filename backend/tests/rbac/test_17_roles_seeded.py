import pytest

from apps.authorization.models import Role


@pytest.mark.django_db
def test_all_17_roles_exist(seed_rbac):
    assert Role.objects.filter(is_system_role=True).count() == 17
