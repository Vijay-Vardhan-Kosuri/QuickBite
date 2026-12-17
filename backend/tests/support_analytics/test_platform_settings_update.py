import pytest

from apps.platform_settings.models import PlatformSetting


@pytest.mark.django_db
def test_super_admin_updates_platform_setting(make_user, auth_client):
    sa = make_user("sa.set@qb.local", "super_admin", is_superuser=True)
    PlatformSetting.objects.create(key="tax_pct", value="5.0", is_public=True)
    res = auth_client(sa).patch("/api/v1/settings/tax_pct/", {"value": "6.0"}, format="json")
    assert res.status_code == 200
    assert res.data["value"] == "6.0"
