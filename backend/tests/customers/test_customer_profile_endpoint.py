import pytest


@pytest.mark.django_db
def test_customer_profile_dietary_preference(make_user, auth_client):
    cust = make_user("cprof@qb.local", "customer")
    res = auth_client(cust).patch("/api/v1/customers/profile/", {"dietary_preference": "VEG"}, format="json")
    assert res.status_code == 200
    assert res.data["data"]["dietary_preference"] == "VEG"
