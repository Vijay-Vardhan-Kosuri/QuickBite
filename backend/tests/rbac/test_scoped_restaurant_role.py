import uuid

import pytest

from apps.authorization.services import RBACService


@pytest.mark.django_db
def test_scoped_restaurant_permission_isolation(make_user):
    r1, r2 = uuid.uuid4(), uuid.uuid4()
    mgr = make_user("scoped.mgr@qb.local", "restaurant_manager", restaurant_id=r1)
    assert RBACService.has_permission(mgr, "menu.manage", restaurant_id=r1) is True
    assert RBACService.has_permission(mgr, "menu.manage", restaurant_id=r2) is False
