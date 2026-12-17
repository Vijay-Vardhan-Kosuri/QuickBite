import pytest

from apps.authorization.models import PermissionAuditLog
from apps.authorization.services import RBACService


@pytest.mark.django_db
def test_rbac_changes_create_audit_records(make_user):
    sa = make_user("sa.aud@qb.local", "super_admin", is_superuser=True)
    RBACService.create_role(sa, "Audited Role", "audited_role", hierarchy_level=45)
    assert PermissionAuditLog.objects.filter(action=PermissionAuditLog.Action.ROLE_CREATED).exists()
