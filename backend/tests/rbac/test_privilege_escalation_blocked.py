import pytest

from apps.authorization.models import Role
from apps.authorization.services import RBACService
from common.exceptions import ResourceOwnershipError


@pytest.mark.django_db
def test_platform_admin_cannot_assign_super_admin(make_user):
    pa = make_user("pa.esc@qb.local", "platform_admin")
    target = make_user("tgt.esc@qb.local", "customer")
    sa_role = Role.objects.get(slug="super_admin")
    with pytest.raises(ResourceOwnershipError):
        RBACService.assign_role(pa, target, sa_role)
