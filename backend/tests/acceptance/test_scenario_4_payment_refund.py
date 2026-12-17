"""Acceptance Scenario 4: Payment Verification and Refund Workflow."""

from decimal import Decimal

import pytest

from apps.orders.models import Order
from apps.payments.models import Payment
from tests.factories import RestaurantFactory


@pytest.mark.django_db
@pytest.mark.integration
def test_scenario_4_payment_and_refund_flow(make_user, auth_client, customer_with_address):
    cust, addr = customer_with_address
    finance = make_user("sc4.fin@quickbite.local", "finance_manager")
    rest = RestaurantFactory()
    order = Order.objects.create(
        order_number="QB-SC4-001",
        customer=cust,
        restaurant=rest,
        delivery_address=addr,
        status=Order.Status.PENDING_PAYMENT,
        grand_total=Decimal("450.00"),
    )

    cust_client = auth_client(cust)
    init_res = cust_client.post(
        "/api/v1/payments/initiate/",
        {"order_id": str(order.id), "payment_method": "CREDIT_CARD", "idempotency_key": "sc4-idem-1"},
        format="json",
    )
    assert init_res.status_code == 201
    pay_id = init_res.data["data"]["id"]

    ver_res = cust_client.post(f"/api/v1/payments/{pay_id}/verify/", {}, format="json")
    assert ver_res.status_code == 200
    assert ver_res.data["data"]["status"] == "SUCCESS"

    # Cancel and request refund
    cust_client.post(f"/api/v1/orders/{order.id}/cancel/", {"reason": "Changed mind"}, format="json")
    rf_req = cust_client.post(
        "/api/v1/refunds/request/", {"order_id": str(order.id), "reason": "Order cancelled"}, format="json"
    )
    assert rf_req.status_code == 201
    refund_id = rf_req.data["data"]["id"]

    fin_client = auth_client(finance)
    proc_res = fin_client.post(
        f"/api/v1/refunds/{refund_id}/process/", {"approve": True, "notes": "Verified"}, format="json"
    )
    assert proc_res.status_code == 200
    assert proc_res.data["data"]["status"] == "COMPLETED"
    assert Payment.objects.get(id=pay_id).status == Payment.Status.REFUNDED
    assert Order.objects.get(id=order.id).status == Order.Status.REFUNDED
