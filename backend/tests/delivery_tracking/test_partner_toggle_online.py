import pytest


@pytest.mark.django_db
def test_delivery_partner_toggles_online_status(make_user, auth_client):
    dp = make_user("dp2@qb.local", "delivery_partner")
    c = auth_client(dp)
    res = c.post("/api/v1/delivery-partners/toggle-online/", {}, format="json")
    assert res.status_code == 200
    assert res.data["data"]["is_online"] is True
