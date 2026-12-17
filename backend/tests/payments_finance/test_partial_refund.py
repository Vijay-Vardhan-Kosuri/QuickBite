from decimal import Decimal

import pytest

from apps.orders.models import Order
from apps.payments.models import Payment
from apps.refunds.services import RefundService
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_partial_refund_updates_payment_status(make_user, customer_with_address):
    cust, _ = customer_with_address
    fin = make_user("fin.part@qb.local", "finance_manager")
    order = Order.objects.create(
        order_number="QB-PRF-1",
        customer=cust,
        restaurant=RestaurantFactory(),
        status=Order.Status.DELIVERED,
        grand_total=Decimal("400.00"),
    )
    pay = Payment.objects.create(
        order=order, customer=cust, amount=Decimal("400.00"), idempotency_key="prf-1", status=Payment.Status.SUCCESS
    )
    rf = RefundService.request_refund(order, cust, amount=Decimal("150.00"), reason="Missing side")
    RefundService.process_refund(rf, fin, approve=True)
    pay.refresh_from_db()
    assert pay.status == Payment.Status.PARTIALLY_REFUNDED
