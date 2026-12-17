import pytest


@pytest.mark.django_db
def test_platform_analytics_accessible_to_admin(make_user, auth_client):
    pa = make_user("pa.an@qb.local", "platform_admin")
    res = auth_client(pa).get("/api/v1/analytics/platform/")
    assert res.status_code == 200
    assert "gross_order_value" in res.data["data"]
