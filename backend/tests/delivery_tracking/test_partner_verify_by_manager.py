import pytest

from apps.delivery_partners.models import DeliveryPartnerProfile


@pytest.mark.django_db
def test_delivery_manager_verifies_partner(make_user, auth_client):
    dm = make_user("dm.v@qb.local", "delivery_manager")
    dp = DeliveryPartnerProfile.objects.create(user=make_user("dp.v@qb.local", "delivery_partner"))
    res = auth_client(dm).post(f"/api/v1/delivery-partners/{dp.id}/verify/", {"status": "VERIFIED"}, format="json")
    assert res.status_code == 200
    assert res.data["data"]["verification_status"] == "VERIFIED"
