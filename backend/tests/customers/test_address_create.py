import pytest


@pytest.mark.django_db
def test_create_address_auto_sets_first_default(make_user, auth_client):
    cust = make_user("addr1@qb.local", "customer")
    res = auth_client(cust).post(
        "/api/v1/customers/addresses/",
        {"label": "HOME", "street_address": "10 MG Rd", "city": "Bengaluru", "state": "KA", "postal_code": "560001"},
        format="json",
    )
    assert res.status_code == 201
    assert res.data["data"]["is_default"] is True
