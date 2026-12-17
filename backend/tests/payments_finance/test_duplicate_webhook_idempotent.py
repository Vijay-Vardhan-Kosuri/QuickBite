import hashlib
import hmac
import json
from decimal import Decimal

import pytest
from django.conf import settings

from apps.orders.models import Order
from apps.payments.models import Payment
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_duplicate_webhook_callback_is_idempotent(customer_with_address, api_client):
    cust, _ = customer_with_address
    order = Order.objects.create(
        order_number="QB-WH-2",
        customer=cust,
        restaurant=RestaurantFactory(),
        status=Order.Status.PENDING_PAYMENT,
        grand_total=Decimal("200.00"),
    )
    Payment.objects.create(
        order=order,
        customer=cust,
        amount=Decimal("200.00"),
        idempotency_key="wh-2",
        gateway_transaction_id="SBX-WH2",
        status="PENDING",
    )
    body = json.dumps({"gateway_transaction_id": "SBX-WH2", "status": "SUCCESS"}).encode("utf-8")
    sig = hmac.new(settings.PAYMENT_WEBHOOK_SECRET.encode("utf-8"), body, hashlib.sha256).hexdigest()
    r1 = api_client.post(
        "/api/v1/payments/webhook/", data=body, content_type="application/json", HTTP_X_QUICKBITE_SIGNATURE=sig
    )
    r2 = api_client.post(
        "/api/v1/payments/webhook/", data=body, content_type="application/json", HTTP_X_QUICKBITE_SIGNATURE=sig
    )
    assert r1.status_code == 200 and r2.status_code == 200
