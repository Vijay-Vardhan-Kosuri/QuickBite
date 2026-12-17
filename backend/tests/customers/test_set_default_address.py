import pytest

from apps.customers.models import CustomerAddress


@pytest.mark.django_db
def test_switch_default_address(make_user, auth_client):
    cust = make_user("addr4@qb.local", "customer")
    a1 = CustomerAddress.objects.create(
        user=cust, label="HOME", street_address="A1", city="BLR", state="KA", postal_code="560001", is_default=True
    )
    a2 = CustomerAddress.objects.create(
        user=cust, label="WORK", street_address="A2", city="BLR", state="KA", postal_code="560002", is_default=False
    )
    res = auth_client(cust).post(f"/api/v1/customers/addresses/{a2.id}/set-default/", {}, format="json")
    assert res.status_code == 200
    a1.refresh_from_db()
    assert a1.is_default is False
