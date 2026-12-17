import pytest

from apps.authorization.services import RBACService


@pytest.mark.django_db
def test_super_admin_updates_custom_role_permissions(make_user):
    sa = make_user("sa.perm@qb.local", "super_admin", is_superuser=True)
    role = RBACService.create_role(sa, "Temp Role", "temp_role", hierarchy_level=45)
    RBACService.set_role_permissions(sa, role, ["order.read", "report.read"])
    assert role.role_permissions.count() == 2
