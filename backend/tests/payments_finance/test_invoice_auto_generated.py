from decimal import Decimal

import pytest

from apps.invoices.models import Invoice
from apps.orders.models import Order
from apps.payments.models import Payment
from apps.payments.services import PaymentService
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_invoice_created_on_payment_verification(customer_with_address):
    cust, _ = customer_with_address
    order = Order.objects.create(
        order_number="QB-INV-1",
        customer=cust,
        restaurant=RestaurantFactory(),
        status=Order.Status.PENDING_PAYMENT,
        grand_total=Decimal("315.00"),
    )
    pay = Payment.objects.create(
        order=order,
        customer=cust,
        amount=Decimal("315.00"),
        idempotency_key="inv-1",
        gateway_transaction_id="SBX-INV1",
        status="PENDING",
    )
    PaymentService.verify_payment(pay)
    assert Invoice.objects.filter(order=order).exists()
