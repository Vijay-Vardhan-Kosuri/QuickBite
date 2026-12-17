import pytest

from apps.authorization.services import RBACService


@pytest.mark.django_db
def test_super_admin_has_hierarchy_zero(make_user):
    sa = make_user("sa.lvl@qb.local", "super_admin", is_superuser=True)
    assert RBACService.get_highest_authority_level(sa) == 0
