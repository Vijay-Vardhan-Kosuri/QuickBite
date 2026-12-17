import pytest


@pytest.mark.django_db
def test_checkout_empty_cart_fails(customer_with_address, auth_client):
    cust, addr = customer_with_address
    res = auth_client(cust).post(
        "/api/v1/orders/checkout/", {"address_id": str(addr.id), "payment_method": "UPI"}, format="json"
    )
    assert res.status_code == 422
