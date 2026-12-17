import pytest

from apps.customers.models import CustomerAddress


@pytest.mark.django_db
def test_customer_cannot_delete_another_customers_address(make_user, auth_client):
    c1 = make_user("c1.addr@qb.local", "customer")
    c2 = make_user("c2.addr@qb.local", "customer")
    a1 = CustomerAddress.objects.create(
        user=c1, label="HOME", street_address="A1", city="BLR", state="KA", postal_code="560001"
    )
    res = auth_client(c2).delete(f"/api/v1/customers/addresses/{a1.id}/")
    assert res.status_code == 404
