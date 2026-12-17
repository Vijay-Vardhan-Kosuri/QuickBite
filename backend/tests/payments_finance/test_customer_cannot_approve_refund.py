from decimal import Decimal

import pytest

from apps.orders.models import Order
from apps.payments.models import Payment
from apps.refunds.services import RefundService
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_customer_forbidden_from_processing_refund(customer_with_address, auth_client):
    cust, _ = customer_with_address
    order = Order.objects.create(
        order_number="QB-RFF-1",
        customer=cust,
        restaurant=RestaurantFactory(),
        status=Order.Status.DELIVERED,
        grand_total=Decimal("200.00"),
    )
    Payment.objects.create(
        order=order, customer=cust, amount=Decimal("200.00"), idempotency_key="rff-1", status=Payment.Status.SUCCESS
    )
    rf = RefundService.request_refund(order, cust, reason="Cold food")
    res = auth_client(cust).post(f"/api/v1/refunds/{rf.id}/process/", {"approve": True}, format="json")
    assert res.status_code == 403
