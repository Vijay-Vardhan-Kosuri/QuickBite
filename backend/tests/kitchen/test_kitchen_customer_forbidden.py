import pytest


@pytest.mark.django_db
def test_customer_cannot_access_kitchen_queue(make_user, auth_client):
    cust = make_user("kc@qb.local", "customer")
    assert auth_client(cust).get("/api/v1/kitchen/tickets/").status_code == 403
