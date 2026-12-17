import pytest

from apps.authorization.services import RBACService
from common.exceptions import ResourceOwnershipError


@pytest.mark.django_db
def test_manager_cannot_create_higher_role(make_user):
    mgr = make_user("mgr.esc@qb.local", "operations_manager")
    with pytest.raises(ResourceOwnershipError):
        RBACService.create_role(mgr, "Shadow Admin", "shadow_admin", hierarchy_level=5)
