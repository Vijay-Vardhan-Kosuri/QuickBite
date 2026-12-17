from decimal import Decimal

import pytest

from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_payment_failure_keeps_order_pending(customer_with_address, auth_client):
    cust, _ = customer_with_address
    order = Order.objects.create(
        order_number="QB-PAY-2",
        customer=cust,
        restaurant=RestaurantFactory(),
        status=Order.Status.PENDING_PAYMENT,
        grand_total=Decimal("250.00"),
    )
    c = auth_client(cust)
    init = c.post(
        "/api/v1/payments/initiate/",
        {"order_id": str(order.id), "payment_method": "UPI", "idempotency_key": "fail-key-1"},
        format="json",
    )
    ver = c.post(f"/api/v1/payments/{init.data['data']['id']}/verify/", {"simulate_failure": True}, format="json")
    assert ver.status_code == 200
    assert ver.data["data"]["status"] == "FAILED"
    order.refresh_from_db()
    assert order.status == Order.Status.PENDING_PAYMENT
