import pytest

from apps.authorization.models import Role
from apps.authorization.services import RBACService


@pytest.mark.django_db
def test_revoke_role_removes_permission(make_user):
    sa = make_user("sa.rev@qb.local", "super_admin", is_superuser=True)
    user = make_user("u.rev@qb.local", "marketing_manager")
    assert RBACService.has_permission(user, "coupon.manage") is True
    RBACService.revoke_role(sa, user, Role.objects.get(slug="marketing_manager"))
    assert RBACService.has_permission(user, "coupon.manage") is False
