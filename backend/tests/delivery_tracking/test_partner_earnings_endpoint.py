import pytest


@pytest.mark.django_db
def test_delivery_partner_can_view_own_earnings(make_user, auth_client):
    dp = make_user("dp.e@qb.local", "delivery_partner")
    res = auth_client(dp).get("/api/v1/delivery-partners/earnings/")
    assert res.status_code == 200
    assert isinstance(res.data["data"], list)
