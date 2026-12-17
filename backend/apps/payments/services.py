"""Sandbox payment gateway integration with idempotency and webhook verification."""

import hashlib
import hmac
import secrets

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.audit_logs.models import AuditLog
from apps.orders.models import Order
from apps.orders.services import OrderStateMachine
from common.exceptions import BusinessRuleViolation, ResourceOwnershipError

from .models import Payment


class PaymentService:
    @staticmethod
    @transaction.atomic
    def initiate_payment(
        order: Order, user, payment_method: str, idempotency_key: str, masked_account: str = ""
    ) -> Payment:
        if order.customer_id != user.id and not user.is_superuser:
            raise ResourceOwnershipError("You cannot pay for another user's order.")

        existing = Payment.objects.filter(idempotency_key=idempotency_key).first()
        if existing:
            return existing

        if order.status not in (Order.Status.PENDING_PAYMENT, Order.Status.PLACED):
            raise BusinessRuleViolation(f"Order {order.order_number} is not awaiting payment.")

        return Payment.objects.create(
            order=order,
            customer=user,
            amount=order.grand_total,
            payment_method=payment_method,
            status=Payment.Status.PENDING,
            idempotency_key=idempotency_key,
            gateway_transaction_id=f"SBX-{secrets.token_hex(6).upper()}",
            masked_account=masked_account,
        )

    @staticmethod
    @transaction.atomic
    def verify_payment(payment: Payment, simulate_failure: bool = False, failure_reason: str = "") -> Payment:
        payment = Payment.objects.select_for_update().select_related("order").get(id=payment.id)
        if payment.status == Payment.Status.SUCCESS:
            return payment  # Idempotent duplicate verification

        if simulate_failure:
            payment.status = Payment.Status.FAILED
            payment.failure_reason = failure_reason or "Sandbox gateway declined transaction."
            payment.gateway_response = {"mode": settings.PAYMENT_GATEWAY_MODE, "verified": False}
            payment.save()
            return payment

        payment.status = Payment.Status.SUCCESS
        payment.verified_at = timezone.now()
        payment.gateway_response = {"mode": settings.PAYMENT_GATEWAY_MODE, "verified": True}
        payment.save()

        if payment.order.status == Order.Status.PENDING_PAYMENT:
            OrderStateMachine.transition(
                payment.order,
                Order.Status.PLACED,
                actor=payment.customer,
                reason="Payment verified",
            )

        from apps.invoices.services import InvoiceService

        InvoiceService.create_for_order(payment.order)
        AuditLog.record(payment.customer, "PAYMENT_VERIFIED", "Payment", payment.id, f"Amount {payment.amount}")
        return payment

    @staticmethod
    def verify_webhook_signature(raw_body: bytes, signature: str) -> bool:
        secret = settings.PAYMENT_WEBHOOK_SECRET.encode("utf-8")
        expected = hmac.new(secret, raw_body, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature or "")

    @staticmethod
    @transaction.atomic
    def handle_webhook(gateway_transaction_id: str, event_status: str) -> Payment:
        payment = Payment.objects.select_for_update().filter(gateway_transaction_id=gateway_transaction_id).first()
        if not payment:
            raise BusinessRuleViolation("Payment transaction not found.")
        if payment.status == Payment.Status.SUCCESS and event_status == "SUCCESS":
            return payment  # Idempotent duplicate webhook handling
        return PaymentService.verify_payment(payment, simulate_failure=(event_status != "SUCCESS"))
