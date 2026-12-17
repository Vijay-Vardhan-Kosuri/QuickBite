import pytest


@pytest.mark.django_db
def test_invalid_short_postal_code_rejected(make_user, auth_client):
    cust = make_user("addr2@qb.local", "customer")
    res = auth_client(cust).post(
        "/api/v1/customers/addresses/",
        {"label": "HOME", "street_address": "10 MG Rd", "city": "BLR", "state": "KA", "postal_code": "12"},
        format="json",
    )
    assert res.status_code == 422
