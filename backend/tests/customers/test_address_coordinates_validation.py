import pytest


@pytest.mark.django_db
def test_invalid_latitude_rejected(make_user, auth_client):
    cust = make_user("addr3@qb.local", "customer")
    res = auth_client(cust).post(
        "/api/v1/customers/addresses/",
        {
            "label": "HOME",
            "street_address": "10 MG Rd",
            "city": "BLR",
            "state": "KA",
            "postal_code": "560001",
            "latitude": "95.000000",
            "longitude": "77.000000",
        },
        format="json",
    )
    assert res.status_code == 400
