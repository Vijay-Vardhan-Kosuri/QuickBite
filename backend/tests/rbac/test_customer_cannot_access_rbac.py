import pytest


@pytest.mark.django_db
def test_customer_forbidden_from_rbac_management(make_user, auth_client):
    cust = make_user("c.rbac@qb.local", "customer")
    assert auth_client(cust).get("/api/v1/rbac/roles/").status_code == 403
