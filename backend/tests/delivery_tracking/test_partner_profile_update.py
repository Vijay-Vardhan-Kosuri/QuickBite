import pytest


@pytest.mark.django_db
def test_delivery_partner_updates_vehicle_profile(make_user, auth_client):
    dp = make_user("dp1@qb.local", "delivery_partner")
    res = auth_client(dp).patch(
        "/api/v1/delivery-partners/me/", {"vehicle_type": "SCOOTER", "vehicle_number": "KA-05-1234"}, format="json"
    )
    assert res.status_code == 200
    assert res.data["data"]["vehicle_number"] == "KA-05-1234"
