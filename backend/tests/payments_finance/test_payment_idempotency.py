from decimal import Decimal

import pytest

from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_duplicate_idempotency_key_returns_same_payment(customer_with_address, auth_client):
    cust, _ = customer_with_address
    order = Order.objects.create(
        order_number="QB-PAY-1",
        customer=cust,
        restaurant=RestaurantFactory(),
        status=Order.Status.PENDING_PAYMENT,
        grand_total=Decimal("250.00"),
    )
    c = auth_client(cust)
    p1 = c.post(
        "/api/v1/payments/initiate/",
        {"order_id": str(order.id), "payment_method": "UPI", "idempotency_key": "same-key-1"},
        format="json",
    )
    p2 = c.post(
        "/api/v1/payments/initiate/",
        {"order_id": str(order.id), "payment_method": "UPI", "idempotency_key": "same-key-1"},
        format="json",
    )
    assert p1.data["data"]["id"] == p2.data["data"]["id"]
