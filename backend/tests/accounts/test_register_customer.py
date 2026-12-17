import pytest


@pytest.mark.django_db
def test_register_customer_success(api_client, seed_rbac):
    res = api_client.post(
        "/api/v1/auth/register/",
        {"email": "newcust@qb.local", "full_name": "New Cust", "password": "StrongPassword!123"},
        format="json",
    )
    assert res.status_code == 201
    assert res.data["data"]["user"]["email"] == "newcust@qb.local"
    assert "access" in res.data["data"]["tokens"]
